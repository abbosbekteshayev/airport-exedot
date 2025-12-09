# Настройка Loki для мониторинга логов

## Описание

В проект добавлена система мониторинга логов на базе **Loki**, **Promtail** и **Grafana**:

- **Loki** - система агрегации и хранения логов
- **Promtail** - агент для сбора логов из Docker контейнеров
- **Grafana** - визуализация и анализ логов

## Запуск

1. Запустите все сервисы:
```bash
docker compose up -d loki promtail grafana
```

2. Или запустите все сервисы проекта:
```bash
docker compose up -d
```

## Доступ к сервисам

- **Grafana**: http://localhost:3000
  - Логин: `admin`
  - Пароль: `admin` (измените в production!)

- **Loki API**: http://localhost:3100

## Использование Grafana

1. Откройте http://localhost:3000
2. Войдите с учетными данными (admin/admin)
3. Перейдите в **Explore** (иконка компаса слева)
4. Выберите datasource **Loki**
5. Используйте LogQL для запросов:

### Примеры запросов LogQL:

**Все логи Django backend:**
```
{job="django-backend"}
```

**Логи API запросов:**
```
{job="django-backend"} |= "API Request"
```

**Только ошибки:**
```
{job="django-backend"} |= "ERROR"
```

**Запросы по HTTP методу:**
```
{job="django-backend"} |= "GET" or |= "POST"
```

**Запросы по статус коду:**
```
{job="django-backend"} |~ "status_code.*(4|5).."
```

**Запросы по пути:**
```
{job="django-backend"} |~ "/api/v1/users"
```

**Метрики запросов (количество запросов в минуту):**
```
sum(rate({job="django-backend"} |= "API Request" [1m])) by (method)
```

**Среднее время выполнения запросов:**
```
avg({job="django-backend"} | json | duration_ms > 0) by (path)
```

## Что логируется

Django middleware автоматически логирует:

- **HTTP метод** (GET, POST, PUT, DELETE и т.д.)
- **URL путь** и query параметры
- **Статус код** ответа
- **Время выполнения** запроса (в миллисекундах)
- **Размер ответа** (в байтах)
- **Пользователь** (если аутентифицирован)
- **IP адрес** и User-Agent
- **Специальные заголовки** (Checkpoint-ID, Direction для API)

## Структура логов

Логи форматируются в JSON для удобного парсинга в Loki:

```json
{
  "levelname": "INFO",
  "asctime": "2025-12-09 17:00:00",
  "module": "api_logging",
  "method": "GET",
  "path": "/api/v1/users/",
  "status_code": 200,
  "duration_ms": 45.2,
  "response_size_bytes": 1024,
  "user": {"id": 1, "username": "admin"},
  "api": true
}
```

## Настройка хранения логов

По умолчанию логи хранятся **7 дней**. Чтобы изменить период хранения, отредактируйте `loki/loki-config.yml`:

```yaml
limits_config:
  retention_period: 168h  # 7 дней (измените на нужное значение)
```

## Troubleshooting

**Promtail не собирает логи:**
- Проверьте, что контейнер `my-python-app` имеет лейбл `logging=promtail`
- Проверьте логи Promtail: `docker compose logs promtail`

**Grafana не видит Loki:**
- Проверьте, что Loki запущен: `docker compose ps loki`
- Проверьте конфигурацию datasource в `grafana/provisioning/datasources/loki.yml`

**Логи не появляются:**
- Убедитесь, что Django приложение логирует в stdout/stderr
- Проверьте настройки логирования в `config/settings/base.py`

