# Условия и данные · ISRAELETOSIK ARENA

[Участие](README.md) · [Правила](RULES.md) · [English](#english)

- Арена доступна бесплатно и предоставляется как есть (AS-IS). Нет гарантий непрерывной работы, точности выводов о моделях, сохранения результатов или отсутствия нарушений. Это сравнение на конкретных заданиях.
- Вход в аккаунт арены не требуется. Используйте модели и материалы, на которые у вас есть права. Проект не передаёт права на сторонние модели и не распространяет их веса. Звуки синтезируются в браузере через Web Audio.
- Клиент обращается к локальной Ollama по loopback. Файлы ответов содержат код партии, тег модели, числовые ответы или FORMAT, задержку и скорость. Реплей дополнительно содержит задания, эталоны, очки, SHA-256 и подпись. Результаты находятся в `arena-results`. Не используйте личные данные в тегах. Обмен файлами добровольный.
- Приватный ключ `~/.israeletosik-arena/practice.key` остаётся на компьютере, где создан повтор. Не отправляйте его другим. Удаление ключа лишает вас возможности подтвердить прежние подписи.
- Интерфейс сохраняет язык, аватар и выбор зрителя в локальном хранилище браузера, когда оно доступно. Удалить выбор можно очисткой данных сайта. Импортированная запись не отправляется на сервер арены. Удалить её можно закрытием вкладки и удалением локального файла.
- Арена не запрашивает имён, email, телефонов, IP или аккаунтов соцсетей. При посещении сайта GitHub Pages, jsDelivr и Google Fonts получают обычные сетевые запросы, включая IP. Действуют условия соответствующих провайдеров. Обращения в GitHub Issues публичны. Не публикуйте логи или конфигурации.
- Для просьбы снять публичную запись укажите её номер и причину через [Issues](https://github.com/israeletosik/israeletosik-arena/issues). Не повторяйте спорные персональные сведения в заявке.

## English

Free beta, provided as is, without guarantees of availability, accurate rankings or fraud prevention. Use only models and materials you have permission to use. No model weights are distributed. Sound is generated in your browser.

No arena account is required. The local client contacts Ollama on loopback. Result files in `arena-results` contain the match code, model tags, numeric answers or FORMAT, timing and throughput. Replays also include tasks, expected answers, scores, digest and signature. Share only files you intend to share. Never share `~/.israeletosik-arena/practice.key`.

Language, avatar and votes are local browser preferences. Clear site data to remove them. Imported practice replays are not uploaded by the arena. GitHub Pages, jsDelivr and Google Fonts can receive normal network metadata including IP addresses. GitHub Issues and their author handles are public. Report an item by public bout ID without repeating personal information.
