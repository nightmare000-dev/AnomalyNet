LEXICON_RU = {
    "/start": "<b>Привет!</b> 👋\n\nЯ слежу за анализатором сетевого трафика и пишу сюда, "
              "когда он находит атаку в загруженном CSV-файле.\n\n"
              "Ваш chat id: <code>{chat_id}</code>\n\n{status}",
    "start_owner": "✅ Он совпадает с ADMIN_CHAT_ID, уведомления будут приходить вам.",
    "start_guest": "ℹ️ Чтобы получать уведомления, впишите этот номер в ADMIN_CHAT_ID "
                   "(файл <code>bot/config/config.py</code> или <code>.env</code>) "
                   "и перезапустите бота.",
    "/help": "<b>Что я умею</b>\n\n"
             "Когда сайт находит атаку в загруженном файле, я присылаю сводку: "
             "сколько потоков подозрительные, какие типы атак и в какой части файла.\n\n"
             "<b>Команды</b>\n"
             "/start — приветствие и ваш chat id\n"
             "/id — только chat id\n"
             "/test — тестовое уведомление (только владельцу)",
    "/id": "Ваш chat id: <code>{chat_id}</code>",
    "other_answer": "Я умею только присылать уведомления об атаках. Список команд: /help",
    "not_owner": "Эта команда доступна только владельцу бота.",
    "test_note": "🧪 <i>Тестовое уведомление, данные вымышлены.</i>\n\n",

    # Уведомление об атаке
    "alert_title": "🚨 <b>Обнаружена сетевая атака</b>",
    "alert_file": "📄 <code>{name}</code>",
    "alert_time": "🕒 {time}",
    "alert_summary": "📊 <b>Сводка</b>",
    "alert_flows": "Потоков в файле: <b>{flows}</b>",
    "alert_attack_flows": "Похожи на атаку: <b>{count}</b> ({share})",
    "alert_confidence": "Уверенность модели: <b>{value}</b>",
    "alert_span": "Атакующие потоки: примерно с {start} % до {end} % файла",
    "alert_types": "🎯 <b>Типы атак</b>",
    "alert_more_types": "…и ещё типов атак: {count}",
}

# Названия типов атак CICIDS2017 (ключ: название в нижнем регистре, без знаков)
ATTACK_NAMES_RU = {
    "ddos": "распределённый отказ в обслуживании",
    "dos hulk": "DoS-атака HTTP-запросами",
    "dos goldeneye": "DoS-атака на веб-сервер",
    "dos slowloris": "медленные HTTP-запросы, исчерпание соединений",
    "dos slowhttptest": "медленные HTTP-запросы, исчерпание соединений",
    "portscan": "сканирование портов",
    "ftp patator": "подбор паролей к FTP",
    "ssh patator": "подбор паролей к SSH",
    "bot": "трафик ботнета",
    "infiltration": "проникновение в сеть",
    "heartbleed": "эксплуатация уязвимости Heartbleed",
    "web attack brute force": "подбор паролей к веб-приложению",
    "web attack xss": "межсайтовый скриптинг (XSS)",
    "web attack sql injection": "SQL-инъекция",
}
