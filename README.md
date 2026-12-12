# Проверка доступности комнаты

Программа на Python 3.12 читает один JSON-объект из stdin и выводит JSON с полями `success` и `message`. Записи о бронировании не сохраняются. Интервалы в одной комнате могут касаться концами. Время начала и конца задаётся с часовым поясом.

```bash
python src/main.py <<'JSON'
{"room":"A","start":"2026-11-06T10:00:00Z","end":"2026-11-06T11:00:00Z","existing_bookings":[{"room":"A","start":"2026-11-06T11:00:00Z","end":"2026-11-06T12:00:00Z"}]}
JSON
```

Ответ для примера — `{"success": true, "message": "Room 'A' is available"}`. Если существующую бронь перенести на 10:59, возникнет конфликт. При ошибке данных или конфликте поле `success` равно `false`.

## Проверки

Для самой программы и тестов достаточно стандартной библиотеки. В чистом виртуальном окружении из корня репозитория выполните следующие команды. Для последней проверки нужен Git и оболочка Bash в Linux.

```bash
python -m pip install -r requirements-ci.txt
ruff check --target-version py312 --select E4,E7,E9,F,FURB162 .
git ls-files -z | xargs -0 -r detect-secrets-hook --no-verify --
python -m unittest discover -s tests -v
```

При push и pull request эти команды выполняет [CI](.github/workflows/ci.yml). Сканер просматривает отслеживаемые файлы текущего состояния репозитория. Тесты включают запуск консольной программы с повреждённым JSON.
