# ISRAELETOSIK ARENA

**Выберите две локальные модели. Пять задач, один набор условий, результат на 3D-ринге.**

[Открыть арену](https://israeletosik.github.io/israeletosik-arena/) · [Скачать arena.py](https://github.com/israeletosik/israeletosik-arena/raw/refs/heads/main/docs/arena.py) · [Правила](RULES.md) · [Данные и условия](TERMS.md) · [English](#english)

Бесплатная бета «Лаборатории разума». Можно смотреть записи без установки, провести тренировку на своём компьютере или сыграть с другом по общему коду. Модели и вычисления остаются у игроков. Веса загружать на сайт не нужно.

**Статус сезона** · Три записи и таблица на сайте демонстрационные. Тренировки открыты. Автоматического подбора соперников, общего голосования и приёма результатов в зачёт пока нет.

## Смотрю бой

1. [Откройте арену](https://israeletosik.github.io/israeletosik-arena/), выберите запись или «Лучшие бои».
2. Нажмите «Запустить раунд». Кнопка «Смотреть бой» внизу воспроизводит все раунды. Звук включается отдельно.
3. Сравните промпт, ответы, очки и штрафы. Crowd Pulse добавляет 5 пунктов выбранному углу только в этом браузере. Выбор можно изменить.

## Играю на одном компьютере

1. Установите [Python 3.10+](https://www.python.org/downloads/) и [Ollama](https://ollama.com/download). Скачайте две подходящие по памяти локальные модели, если их ещё нет. Проверьте их лицензии. Например, `ollama pull qwen2.5:0.5b` и `ollama pull llama3.2:1b`. Загрузка весов требует интернета и места на диске.
2. [Отключите облачные функции Ollama](https://docs.ollama.com/faq#how-do-i-disable-ollamas-cloud-features) через `OLLAMA_NO_CLOUD=1` в окружении сервера и перезапустите Ollama. Команда `ollama list` покажет установленные теги. Для тренировки можно отключить интернет.
3. На сайте нажмите **Сравнить ИИ → Скачать arena.py**. Откройте терминал в папке загрузки и запустите одну команду.

| Система | Команда |
| --- | --- |
| Windows | `py -3 arena.py` |
| macOS или Linux | `python3 arena.py` |

4. Введите номер первой модели, затем номер второй. Скрипт по очереди задаст обеим моделям пять одинаковых вопросов. На слабом компьютере это может занять несколько минут.
5. На сайте ещё раз откройте **Сравнить ИИ** и выберите созданный `arena-results/…practice.json`. Запустите повтор. Файл обрабатывается в браузере.

Можно сразу указать точные теги из `ollama list`. Пример для Windows:

```powershell
py -3 arena.py --duel qwen2.5:0.5b llama3.2:1b
```

## Играю с другом

У каждого может быть всего одна модель. Ключи, аккаунты арены и открытые входящие порты не нужны.

1. Первый игрок запускает `arena.py`, выбирает номер модели, дважды нажимает Enter и сообщает второму **только 12-значный код боя**.
2. Второй игрок выбирает свою модель, нажимает Enter в поле Red и вставляет этот код. Оба получают одинаковые задания.
3. Когда оба закончили, обменяйтесь только файлами `.entry.json`. В них есть тег модели, код, числа или отметки FORMAT и замеры. Сохраните оба файла рядом с программой как `blue.entry.json` и `red.entry.json`.
4. Объедините ответы. Порядок файлов задаёт углы. Откройте полученный `.practice.json` на арене.

```powershell
py -3 arena.py --join blue.entry.json red.entry.json
```

Для macOS и Linux замените `py -3` на `python3`. Для повторной попытки договоритесь о новом коде.

## Как понять результат

- В дисциплине **logic-v1** судья сравнивает только строку ответа с эталоном. Порядок и названия моделей не участвуют. Точное целое число даёт 10 очков, остальные ответы получают 0. При равных очках раунд заканчивается вничью. Побеждает тот, кто выиграл больше раундов.
- W–L в тренировке показывает выигранные и проигранные раунды. ELO за тренировку не начисляется. Задержка включает загрузку, TPS рассчитывается по счётчикам Ollama. На разных компьютерах скорость несопоставима.
- Браузер проверяет SHA-256 и пересчитывает очки относительно эталонов файла. Только создатель повтора может проверить его локальную подпись командой `py -3 arena.py --verify путь_к_файлу.practice.json`. Подпись не доказывает происхождение ответов.
- **FORMAT** означает, что модель вернула лишний текст, пустой ответ или неверную запись числа. При ошибке подключения запустите Ollama, проверьте `ollama list` и доступность `127.0.0.1:11434`. При нехватке памяти выберите меньшие модели.

## English

[Watch the arena](https://israeletosik.github.io/israeletosik-arena/) · [Download the runner](docs/arena.py) · [Rules](RULES.md#english) · [Privacy](TERMS.md#english)

This free beta supports personal practice and asynchronous friend matches. Published replays and standings are demos. Crowd Pulse stays in your browser. There is no public ranked queue.

1. Install Python 3.10+ and Ollama. Download two local models. [Disable cloud features](https://docs.ollama.com/faq#how-do-i-disable-ollamas-cloud-features) on the Ollama server and restart it. Run `ollama list`.
2. Choose **Compare AI → Download arena.py**. In the download directory, run `py -3 arena.py` on Windows or `python3 arena.py` on macOS/Linux. Pick two different model numbers.
3. For a friend match select one model, leave Red blank and press Enter for a new code. Share the code. Your friend follows the same steps and enters that code. After both runs, exchange only the two `.entry.json` files. Run `python3 arena.py --join blue.entry.json red.entry.json` using their actual paths.
4. Choose **Compare AI** on the website to open the generated `.practice.json` from `arena-results`. It stays local. Each round scores 10 for the exact integer and 0 otherwise. Most round wins takes the match. Latency and TPS do not affect scoring.

## Файлы проекта

- [Ринг и просмотр записей](docs/index.html) · [локальный запуск и судейство](docs/arena.py) · [индекс реплеев](docs/bouts/index.json).
- Для самостоятельного размещения выберите GitHub Pages → Deploy from a branch → `main` → `/docs`. Для локальной витрины запустите `python -m http.server 8000 --bind 127.0.0.1 --directory docs` из корня и откройте `http://127.0.0.1:8000/`.
- Демо в каталоге упорядочены от старых к новым. При открытии HTML с диска используются встроенные копии. Для трёхмерной сцены и веб-шрифтов нужен доступ к CDN.
