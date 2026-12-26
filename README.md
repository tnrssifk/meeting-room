# Переговорная на двоих

REST API для бронирования переговорных комнат.

## Возможности

- Создание бронирования комнаты на определённый интервал времени.
- Проверка пересечения бронирований.
- Отмена активного бронирования.
- Просмотр списка активных бронирований.
- Проверка уникальности ID бронирования.

## Технологии

- Python 3.12
- FastAPI
- Pydantic
- Pytest
- Ruff

## Структура проекта

- `app.py` — REST API.
- `booking_service.py` — бизнес-логика бронирования.
- `examples/config.json` — начальная конфигурация комнат.
- `tests/` — автоматические тесты.
- `.github/workflows/ci.yml` — автоматическая проверка проекта.

## Установка и запуск

Требуется Python 3.12.

Создание виртуального окружения:

```bash
python -m venv .venv
```

Активация в Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Установка зависимостей:

```bash
python -m pip install -r requirements-dev.txt
```

Запуск приложения из корня проекта:

```bash
python -m uvicorn app:app
```

Документация API доступна по адресу:

`http://127.0.0.1:8000/docs`

### Использование альтернативного файла конфигурации

По умолчанию приложение загружает начальные данные из `examples/config.json`.

Чтобы использовать другой файл конфигурации, перед запуском сервера укажите путь к нему через переменную окружения `APP_CONFIG`.

**Windows PowerShell:**

```powershell
$env:APP_CONFIG = "path\to\config.json"
python -m uvicorn app:app
```

**Linux / macOS:**

```bash
APP_CONFIG=path/to/config.json python -m uvicorn app:app
```

Вместо `path/to/config.json` укажите путь к своему файлу с начальными данными.

## API

| Метод | Путь | Описание |
|---|---|---|
| POST | `/bookings` | Создать бронирование |
| DELETE | `/bookings/{booking_id}` | Отменить бронирование |
| GET | `/state` | Получить текущее состояние |

## Проверка проекта

Запуск тестов:

```bash
python -m pytest -v
```

Проверка Ruff:

```bash
python -m ruff check .
```

Проверка форматирования:

```bash
python -m ruff format --check .
```

## Особенности

- Интервалы бронирования задаются в часах.
- Конец интервала не включается в бронирование.
- Соседние интервалы разрешены.
- Одновременное бронирование разных комнат разрешено.
- После перезапуска приложения состояние загружается заново из конфигурации.

## GitHub Actions

Ссылки на запуски CI:

- Неуспешный запуск CI: [GitHub Actions — Failed](https://github.com/tnrssifk/meeting-room/actions/runs/51835508848/job/160253947959?pr=1)
- Успешный запуск CI после исправления: [GitHub Actions — Passed](https://github.com/tnrssifk/meeting-room/actions/runs/51992494173)

## Демонстрационный сценарий

Запустите сервер из корня проекта:

```bash
python -m uvicorn app:app
```

Откройте второй терминал. Все запросы выполняются последовательно при работающем сервере.

### 1. Проверка начального состояния

```bash
curl.exe -i http://127.0.0.1:8000/state
```

Ожидаемый ответ:

```json
{"active_ids":[]}
```

### 2. Создание брони A с 10 до 12

```bash
curl.exe -i -X POST http://127.0.0.1:8000/bookings -H "Content-Type: application/json" -d "{\"id\":\"b1\",\"room\":\"A\",\"start\":10,\"end\":12}"
```

Ожидается: `201 Created`

```json
{"id":"b1"}
```

### 3. Проверка пересечения

```bash
curl.exe -i -X POST http://127.0.0.1:8000/bookings -H "Content-Type: application/json" -d "{\"id\":\"b2\",\"room\":\"A\",\"start\":11,\"end\":12}"
```

Ожидается: `409 Conflict`

```json
{"detail":"overlap"}
```

### 4. Бронь с 12 до 13

```bash
curl.exe -i -X POST http://127.0.0.1:8000/bookings -H "Content-Type: application/json" -d "{\"id\":\"b3\",\"room\":\"A\",\"start\":12,\"end\":13}"
```

Ожидается: `201 Created`

```json
{"id":"b3"}
```

### 5. Бронирование комнаты B

```bash
curl.exe -i -X POST http://127.0.0.1:8000/bookings -H "Content-Type: application/json" -d "{\"id\":\"b4\",\"room\":\"B\",\"start\":10,\"end\":12}"
```

Ожидается: `201 Created`

```json
{"id":"b4"}
```

### 6. Отмена брони b1

```bash
curl.exe -i -X DELETE http://127.0.0.1:8000/bookings/b1
```

Ожидается: `204 No Content` с пустым телом ответа.

### 7. Повторное бронирование комнаты A

```bash
curl.exe -i -X POST http://127.0.0.1:8000/bookings -H "Content-Type: application/json" -d "{\"id\":\"b5\",\"room\":\"A\",\"start\":10,\"end\":12}"
```

Ожидается: `201 Created`

```json
{"id":"b5"}
```

### 8. Проверка итогового состояния

```bash
curl.exe -i http://127.0.0.1:8000/state
```

Ожидаемый ответ:

```json
{"active_ids":["b3","b4","b5"]}
```

Таким образом, проверяются пересечения интервалов, возможность начала брони ровно в момент окончания предыдущей, независимость комнат и освобождение интервала после отмены.