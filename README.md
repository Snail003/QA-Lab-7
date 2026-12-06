
## Структура проєкту

- `client.py` — запуск клієнта iperf3 через subprocess.
- `parser.py` — обробка результатів за допомогою модуля re.
- `conftest.py` — фікстури клієнта та сервера, SSH-підключення і логування.
- `iperf_test.py` — параметризовані тести Pytest.
- `requirements.txt` — необхідні бібліотеки.
- `results.log` — журнал результатів тестування.

## Встановлення бібліотек

```cmd
python -m pip install -r requirements.txt
```

## Запуск Python-тестів

```cmd
python -m client
python -m client --speed 5M
python -m client --speed 10M
python -m client --speed 20M
```

Перед запуском необхідно виконати `iperf3 -s` на Ubuntu.

## Запуск Pytest

```cmd
python -m pytest -s -k baseline
python -m pytest -s -k slow
python -m pytest -s -k closed
```

Для Pytest сервер запускається автоматично через SSH. Ручний сервер необхідно попередньо зупинити.

## Критерії тестування

- Transfer > 2 MBytes.
- Bitrate > 20 Mbits/sec.
- Не менше 10 секундних інтервалів.

Реалізовано позитивний, негативний та граничний сценарії тестування. Результати Pytest зберігаються у файлі `results.log` у режимі дозапису.