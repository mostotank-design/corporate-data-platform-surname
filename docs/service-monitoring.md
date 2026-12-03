# Технический мониторинг Corporate Data Platform

Практическая работа №14: диагностика контейнеров, журналов, ресурсов и проверка восстановления Grafana.

## Компоненты

PostgreSQL (`db`), Airflow (`airflow`), RustFS (`rustfs`), Grafana (`grafana`); отдельно работает веб-приложение `app`.

## Основные команды

```powershell
docker compose config --services
docker compose up -d db rustfs grafana airflow
docker compose ps -a
docker compose exec db pg_isready -U corporate_user -d corporate
docker compose exec db psql -U corporate_user -d corporate -c "SELECT COUNT(*) FROM companies;"
docker stats --no-stream
docker compose logs --tail=50 db
docker compose logs --tail=100 airflow
docker compose logs --tail=50 rustfs
docker compose logs --tail=50 grafana
docker compose logs --since=15m --timestamps
```

Поиск предупреждений в PowerShell:

```powershell
docker compose logs --since=15m --timestamps | Select-String -Pattern "\b(ERROR|WARN|WARNING|failed|exception|FATAL|PANIC)\b"
```

## Healthcheck PostgreSQL

Проверка `pg_isready`: каждые 10 секунд, timeout 5 секунд, 5 повторов, start period 20 секунд. Проверка состояния:

```powershell
docker inspect (docker compose ps -q db) --format "{{json .State.Health}}"
```

Она проверяет готовность PostgreSQL принимать подключения, но не наличие таблицы `companies`.

## Базовый мониторинг

`python scripts/check_services.py` опрашивает Compose и Docker Inspect, печатает состояние четырех сервисов, считает работающие контейнеры и формирует `monitoring/reports/service_status.json`. Статус running не подтверждает работоспособность каждой функции приложения.

## Учебный инцидент

Остановите Grafana командой `docker compose stop grafana`; проверьте `docker compose ps -a grafana`, журнал и доступность PostgreSQL. Запустите обратно `docker compose start grafana`, затем проверьте дашборд. Фактические результаты запишите в `monitoring/incident-report.md`.

## Ответы на контрольные вопросы

1. Технический мониторинг — наблюдение за доступностью сервисов, ресурсами и журналами.
2. Он показывает техническое состояние; бизнес-мониторинг отображает предметные показатели.
3. Контейнер может быть запущен, хотя приложение внутри не отвечает.
4. Healthcheck — периодическая автоматическая проверка состояния сервиса.
5. `pg_isready` проверяет, принимает ли PostgreSQL подключения.
6. running — контейнер запущен; healthy — проверка успешна; unhealthy — проверка не проходит установленное число раз.
7. `docker compose ps` показывает сервисы, контейнеры, состояния и порты.
8. `docker inspect` выводит детальное состояние и конфигурацию контейнера.
9. `docker compose logs --tail=50 <service>`.
10. `docker compose logs -f <service>`.
11. Лог Airflow описывает сервис; лог DAG-задачи — выполнение конкретной задачи.
12. `docker stats` показывает текущую нагрузку контейнеров.
13. Признаки нехватки RAM: потребление около лимита, OOM, аварийное завершение или ошибки выделения памяти.
14. ERROR может относиться к отдельной повторенной операции и не означать отказ всего сервиса.
15. Симптом — наблюдаемое проявление; причина — обстоятельство, вызвавшее его.
16. Grafana — клиент; PostgreSQL работает отдельным сервисом.
17. Volume `grafana_data` хранит настройки и Dashboard Grafana.
18. Скрипт хранит время проверки, сервис, статус, health status и сведения об ошибках инспектирования.
19. Состояние контейнера не проверяет SQL-запросы, API или бизнес-функции.
20. Для централизованного мониторинга применяют Prometheus, Grafana Alerting, Loki, OpenTelemetry и систему оповещений.
