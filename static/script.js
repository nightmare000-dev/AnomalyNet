const dropEl = document.getElementById("drop");
const uploadBtn = document.getElementById("uploadBtn");
const csvInput = document.getElementById("csvInput");
const fileNameEl = document.getElementById("fileName");
const verdictEl = document.getElementById("verdict");
const verdictSubEl = document.getElementById("verdictSub");
const stripEl = document.getElementById("strip");
const logWrapEl = document.getElementById("logWrap");
const logEl = document.getElementById("log");

const PREDICT_ENDPOINT = "/predict";
const IDLE_TICKS = 60;
const MAX_LOG = 6;

let busy = false;

buildStrip(IDLE_TICKS);

uploadBtn.addEventListener("click", () => {
  csvInput.click();
});

csvInput.addEventListener("change", () => {
  handleFile(csvInput.files[0]);
});

// drag and drop
dropEl.addEventListener("dragenter", onDragOver);
dropEl.addEventListener("dragover", onDragOver);
dropEl.addEventListener("dragleave", (e) => {
  if (!dropEl.contains(e.relatedTarget)) dropEl.classList.remove("is-over");
});
dropEl.addEventListener("drop", (e) => {
  e.preventDefault();
  dropEl.classList.remove("is-over");
  handleFile(e.dataTransfer.files[0]);
});
// do not let the browser open a file that was dropped next to the panel
window.addEventListener("dragover", (e) => e.preventDefault());
window.addEventListener("drop", (e) => e.preventDefault());

function onDragOver(e) {
  e.preventDefault();
  if (!busy) dropEl.classList.add("is-over");
}

async function handleFile(file) {
  if (!file || busy) return;

  if (!file.name.toLowerCase().endsWith(".csv")) {
    buildStrip(IDLE_TICKS);
    setState("error", "Файл не проверен", `Нужен файл с расширением .csv, а выбран «${file.name}».`);
    csvInput.value = "";
    return;
  }

  busy = true;
  fileNameEl.textContent = `${file.name}, ${formatSize(file.size)}`;
  buildStrip(IDLE_TICKS);
  setState("loading", "Проверяем потоки…", "Модель разбирает каждую строку файла.");

  const formData = new FormData();
  formData.append("file", file);
  const started = performance.now();

  try {
    const response = await fetch(PREDICT_ENDPOINT, {
      method: "POST",
      body: formData,
    });

    if (!response.ok) {
      throw new Error(await readError(response));
    }

    const data = await response.json();
    const seconds = (performance.now() - started) / 1000;
    showResult(file, extractPrediction(data), seconds);
  } catch (err) {
    const message = err instanceof TypeError
      ? "Нет связи с сервером. Проверьте, что он запущен."
      : err.message;
    buildStrip(IDLE_TICKS);
    setState("error", "Файл не проверен", message);
  } finally {
    busy = false;
    csvInput.value = "";
  }
}

function showResult(file, result, seconds) {
  const share = Number.isNaN(result.probability) ? 0 : result.probability;
  const hasCounts = Number.isFinite(result.flows) && Number.isFinite(result.attackFlows);
  const percent = formatPercent(share);

  let sub;
  if (!hasCounts) {
    sub = `Доля потоков, похожих на атаку: ${percent}.`;
  } else if (result.isAttack) {
    sub = `Потоков в файле: ${result.flows}, похожих на атаку: ${result.attackFlows} (${percent}).`;
  } else if (result.attackFlows > 0) {
    sub = `Потоков в файле: ${result.flows}, из них подозрительных: ${result.attackFlows} (${percent}). Для тревоги этого мало.`;
  } else {
    sub = `Потоков в файле: ${result.flows}, все похожи на нормальный трафик.`;
  }

  const timeline = result.timeline && result.timeline.length > 0
    ? result.timeline
    : Array(IDLE_TICKS).fill(share);

  fileNameEl.textContent = `${file.name}, ${formatSize(file.size)}, проверен за ${formatSeconds(seconds)}`;
  setState(
    result.isAttack ? "attack" : "clean",
    result.isAttack ? "Обнаружена атака" : "Атак не найдено",
    sub
  );
  fillStrip(timeline);
  addToLog(file.name, result.isAttack, percent);
}

function setState(state, title, sub) {
  dropEl.dataset.state = state;
  verdictEl.textContent = title;
  verdictSubEl.textContent = sub;

  uploadBtn.disabled = state === "loading";
  if (state === "attack" || state === "clean") {
    uploadBtn.textContent = "Проверить другой файл";
  } else if (state === "error") {
    uploadBtn.textContent = "Выбрать другой файл";
  } else {
    uploadBtn.textContent = "Выбрать CSV";
  }
}

// strip: one tick = one slice of the file
function buildStrip(count) {
  stripEl.replaceChildren();
  stripEl.style.setProperty("--n", count);
  for (let i = 0; i < count; i++) {
    const tick = document.createElement("span");
    tick.className = "tick";
    tick.style.setProperty("--i", i);
    stripEl.appendChild(tick);
  }
}

function fillStrip(timeline) {
  buildStrip(timeline.length);
  // colors are set on the next frame, so that the ticks fade in one by one
  requestAnimationFrame(() => {
    Array.from(stripEl.children).forEach((tick, i) => {
      const share = Number(timeline[i]) || 0;
      tick.style.setProperty("--s", share);
      tick.classList.add(share > 0 ? "hot" : "ok");
      tick.title = `Фрагмент ${i + 1} из ${timeline.length}, подозрительных потоков: ${formatPercent(share)}`;
    });
  });
}

function addToLog(name, isAttack, percent) {
  const item = document.createElement("li");

  const nameEl = document.createElement("span");
  nameEl.className = "name";
  nameEl.textContent = name;
  nameEl.title = name;

  const verdict = document.createElement("span");
  verdict.className = `v ${isAttack ? "hot" : "ok"}`;
  verdict.textContent = isAttack ? "Атака" : "Норма";

  const share = document.createElement("span");
  share.className = "share";
  share.textContent = percent;

  item.append(nameEl, verdict, share);
  logEl.prepend(item);
  while (logEl.children.length > MAX_LOG) logEl.lastElementChild.remove();
  logWrapEl.hidden = false;
}

async function readError(response) {
  try {
    const body = await response.json();
    if (typeof body?.detail === "string") return body.detail;
  } catch (_) {
    // the body is not JSON, use the generic text below
  }
  return `Ошибка сервера (HTTP ${response.status}).`;
}

function extractPrediction(payload) {
  return {
    isAttack: Boolean(payload?.is_attack),
    probability: Number(payload?.probability),
    flows: Number(payload?.flows),
    attackFlows: Number(payload?.attack_flows),
    timeline: Array.isArray(payload?.timeline) ? payload.timeline : null,
  };
}

function formatPercent(value) {
  return `${(value * 100).toLocaleString("ru-RU", { maximumFractionDigits: 2 })}\u00a0%`;
}

function formatSize(bytes) {
  if (bytes < 1024) return `${bytes}\u00a0Б`;
  if (bytes < 1024 * 1024) return `${Math.round(bytes / 1024)}\u00a0КБ`;
  return `${(bytes / 1024 / 1024).toLocaleString("ru-RU", { maximumFractionDigits: 1 })}\u00a0МБ`;
}

function formatSeconds(seconds) {
  return `${seconds.toLocaleString("ru-RU", { maximumFractionDigits: 1 })}\u00a0с`;
}
