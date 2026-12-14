# Corporate Data Platform

Учебный проект по дисциплине «Современные технологии разработки программного обеспечения».

## Назначение

Платформа предназначена для получения, хранения и аналитики корпоративных данных.

## Компоненты

- Веб-приложение — чтение организаций, порт 8000.
- PostgreSQL — операционные данные.
- Apache Airflow — ETL-конвейер, интерфейс на порту 8081.
- RustFS — объектное хранилище с S3 API на порту 9000 и веб-консолью на порту 9001.
- DuckDB — аналитические SQL-запросы к CSV и объектам Data Lake.
- Grafana — мониторинг бизнес-показателей, порт 3000.
- Kubernetes — манифесты развертывания находятся в каталоге kubernetes/.

## Запуск Docker Compose

Создайте локальный .env из безопасного шаблона, заполните все значения и запустите сервисы:

    Copy-Item .env.example .env
    docker compose config --quiet
    docker compose up -d --build
    docker compose ps

Сервисы доступны локально:

- Приложение: http://localhost:8000
- Grafana: http://localhost:3000
- Airflow: http://localhost:8081
- RustFS S3 API: http://localhost:9000
- RustFS Console: http://localhost:9001

Не публикуйте локальный .env и учетные данные.

## Безопасность

В проекте реализованы базовые механизмы:

- локальные секреты исключаются из Git;
- PostgreSQL передает пароли через переменные окружения;
- веб-приложение и Grafana используют отдельные учетные записи с правом чтения;
- Kubernetes получает учетные данные приложения через Secret;
- отчет содержит результаты проверки разрешенных и запрещенных операций.

Перед запуском скопируйте .env.example в .env и задайте собственные значения. При использовании существующего postgres_data сохраните пароль роли corporate_user, созданный ранее: редактирование переменной POSTGRES_PASSWORD само по себе не меняет пароль в уже инициализированной БД.

Документация находится в docs/security.md. Отчеты аудита и проверок — в каталоге security/.

## DuckDB: аналитика данных

Установите зависимости из корня проекта:

    python -m pip install -r analytics/requirements.txt

Запустите исследование и аналитические запросы к RAW CSV:

    python analytics/explore_data.py
    python analytics/analyze_companies.py

Скрипт analyze_companies.py рассчитывает сводные показатели и формирует:

- analytics/reports/city_analytics.csv
- analytics/reports/conclusions.md

Для анализа объектов Data Lake из RustFS:

    python analytics/analyze_rustfs.py

Если DuckDB не может получить объекты из RustFS, загрузите их локально:

    python analytics/download_rustfs.py

Подробнее: docs/data-lake.md и docs/analytics.md.

## Kubernetes

Для приложения требуется локальный Secret, который не хранится в Git. Подготовьте его по инструкции в docs/security.md, затем:

    kubectl apply -f kubernetes/deployment.yaml
    kubectl get pods

## NetworkX: графовая аналитика

Графовый модуль строит модель организаций, городов и отраслей из data/raw/companies.csv. Вершины отражают организации, города и отрасли. Запуск:

    python analytics/graphs/first_graph.py
    python analytics/graphs/build_company_graph.py
    python analytics/graphs/visualize_graph.py

Визуализация сохраняется в analytics/reports/company_graph.png; описание результатов — в analytics/reports/graph_analysis.md.

## Grafana

Datasource и Dashboard автоматически загружаются из каталога grafana/. Dashboard Corporate Data Platform - Overview показывает KPI, диаграммы, таблицу крупнейших организаций и среднюю численность по городам. Интервал обновления — 30 секунд.

## Технический мониторинг

    docker compose ps -a
    docker compose logs --tail=50 db
    docker stats --no-stream
    python scripts/check_services.py

Скрипт сохраняет состояние сервисов в monitoring/reports/service_status.json. Документация: docs/monitoring.md и docs/service-monitoring.md.
