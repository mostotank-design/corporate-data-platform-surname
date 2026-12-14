# Corporate Data Platform

Учебный проект по дисциплине «Современные технологии разработки программного обеспечения».

## Назначение

Платформа предназначена для получения, хранения, обработки и аналитики корпоративных данных.

## Компоненты

- Веб-приложение — чтение организаций, порт 8000.
- PostgreSQL — операционные данные.
- Apache Airflow — ETL-конвейер, интерфейс на порту 8081.
- RustFS — объектное хранилище с S3 API на порту 9000 и веб-консолью на порту 9001.
- DuckDB — аналитические SQL-запросы к CSV и объектам Data Lake.
- NetworkX — анализ графа организаций, городов и отраслей.
- Grafana — мониторинг бизнес-показателей, порт 3000.
- Kubernetes — манифесты развертывания находятся в каталоге kubernetes/.

## Запуск Docker Compose

Создайте локальный .env из примера и заполните все значения:

    Copy-Item .env.example .env

Для уже инициализированной базы сохраните текущий пароль роли corporate_user. Затем проверьте настройки и запустите сервисы:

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

## DuckDB: аналитика данных

Установите зависимости из корня проекта:

    python -m pip install -r analytics/requirements.txt

Запустите исследование и аналитические запросы к RAW CSV:

    python analytics/explore_data.py
    python analytics/analyze_companies.py

Скрипт analyze_companies.py рассчитывает сводные показатели, группировки по городам и отраслям, применяет HAVING и формирует:

- analytics/reports/city_analytics.csv
- analytics/reports/conclusions.md

Для прямого чтения объектов из RustFS через DuckDB:

    python analytics/analyze_rustfs.py

Скрипт использует расширение DuckDB httpfs. Если оно не устанавливается, загрузите объекты через boto3 и проанализируйте локальные копии:

    python analytics/download_rustfs.py

Подробнее: docs/data-lake.md и docs/analytics.md.

## Kubernetes

Манифесты находятся в каталоге kubernetes/. Для локального кластера Docker Desktop приложение использует локальный Secret, который не хранится в Git. Подготовьте его по инструкции в docs/security.md, затем выполните:

    kubectl apply -f kubernetes/deployment.yaml
    kubectl get pods

Основной Deployment называется corporate-data-deployment.

## Автор

Первушин Егор, группа ЭУ 212.

## NetworkX: графовая аналитика

Графовый модуль строит модель организаций, городов и отраслей из data/raw/companies.csv. Вершины имеют типы company, city и industry, а ребра отражают расположение организации в городе и принадлежность к отрасли. Модуль анализирует соседей, общие связи, степени вершин, центральность, компоненты связности и кратчайшие пути.

Установка зависимостей:

    python -m pip install -r analytics/requirements.txt

Запуск примера и анализа:

    python analytics/graphs/first_graph.py
    python analytics/graphs/build_company_graph.py
    python analytics/graphs/visualize_graph.py

Визуализация сохраняется в analytics/reports/company_graph.png, результаты анализа описаны в analytics/reports/graph_analysis.md. Подробности модели: docs/graph-model.md.

## Grafana: мониторинг бизнес-показателей

Grafana подключается к PostgreSQL с использованием отдельной роли grafana_reader. Источник данных и Dashboard автоматически загружаются из каталога grafana/. Дашборд Corporate Data Platform - Overview содержит KPI, диаграммы по городам и отраслям, таблицу крупнейших организаций и среднюю численность по городам. Интервал обновления — 30 секунд.

## Технический мониторинг

    docker compose ps -a
    docker compose logs --tail=50 db
    docker stats --no-stream
    python scripts/check_services.py

Скрипт сохраняет состояние сервисов в monitoring/reports/service_status.json. Документация: docs/monitoring.md и docs/service-monitoring.md.

## Безопасность

В проекте реализованы базовые механизмы:

- локальные секреты исключаются из Git;
- PostgreSQL получает параметры подключения из переменных окружения;
- веб-приложение и Grafana используют отдельные учетные записи только для чтения;
- Kubernetes получает учетные данные приложения через Secret;
- результаты проверок разрешенных и запрещенных операций фиксируются в security/security-test-report.md.

Перед запуском скопируйте .env.example в .env и задайте собственные значения. При использовании существующего postgres_data сохраните прежний пароль corporate_user: изменение POSTGRES_PASSWORD не меняет пароль уже созданной роли PostgreSQL.

Документация по безопасности находится в docs/security.md, результаты аудита — в security/security-audit.md.
