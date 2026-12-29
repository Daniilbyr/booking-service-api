# Booking Service API

API для записи клиентов на услуги. Подходит как отдельный сервис для Telegram-бота или другого клиентского приложения.

## Возможности

- Создание и отмена записей.
- Просмотр записей с фильтром по ресурсу.
- Защита от повторного бронирования одного ресурса на тот же момент на уровне базы данных.
- Нормализация времени в UTC.
- PostgreSQL для запуска в Compose и SQLite для локальных проверок.
- Документация OpenAPI доступна через `/docs`.

## Архитектура

```mermaid
flowchart LR
    C[Telegram-бот или клиент] --> A[FastAPI]
    A --> S[SQLAlchemy]
    S --> D[PostgreSQL]
```

## Запуск через Docker

```bash
docker compose up --build
```

Откройте http://localhost:8000/docs. Конфигурация Compose предназначена для локального демонстрационного запуска.

## Локальный запуск

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[test]"
uvicorn booking_api.main:app --reload
```

По умолчанию используется файл SQLite `bookings.db`. Для PostgreSQL задайте `DATABASE_URL`.

## Пример запроса

```http
POST /bookings
Content-Type: application/json

{
  "resource": "consultation",
  "starts_at": "2030-06-10T12:00:00+03:00",
  "customer_ref": "demo-user"
}
```

Успешное создание возвращает HTTP 201. Повторная запись на тот же ресурс и момент возвращает 409. Отмена выполняется через `POST /bookings/{id}/cancel`.

## Тесты

```bash
python -m unittest discover -s tests -v
```

Тесты используют временную базу SQLite. Слоты определяются моментом начала, длительность услуг и пересечения интервалов в демо не рассчитываются.
