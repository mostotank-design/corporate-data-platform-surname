# Безопасность Corporate Data Platform

## Назначение

В проект добавлены базовые механизмы защиты учетных данных и разграничения доступа к PostgreSQL по принципу минимальных привилегий.

## Управление секретами

Локальные параметры задаются в .env, исключенном из Git. Для начала работы скопируйте шаблон:

    Copy-Item .env.example .env

Заполните все значения самостоятельно. Если используется существующий том postgres_data, сохраните фактический пароль роли corporate_user, заданный при первоначальной инициализации PostgreSQL: изменение POSTGRES_PASSWORD в .env не меняет пароль уже созданной роли. Для локальных изменений добавьте новые пароли app_reader и grafana_reader в переменные APP_DB_PASSWORD и GRAFANA_DB_PASSWORD.

Проверяйте Compose без вывода подставленных секретов:

    docker compose config --quiet

Файл .env не является зашифрованным хранилищем. Пользователь с доступом к Docker или компьютеру может получить значения переменных окружения контейнеров.

## Роли PostgreSQL

- corporate_user — существующая учетная запись проекта, пока используется Airflow и для администрирования учебной БД.
- corporate_reader — групповая роль NOLOGIN с правами CONNECT, USAGE и SELECT для таблицы companies.
- app_reader — отдельная учетная запись веб-приложения, участник corporate_reader.
- grafana_reader — отдельная учетная запись Grafana, участник corporate_reader.

Примените роли из PowerShell:

    Get-Content -Raw -Encoding UTF8 security/setup_roles.sql | docker compose exec -T db psql -U corporate_user -d corporate

Задайте пароли интерактивно, чтобы не записывать их в SQL и историю команд:

    docker compose exec db psql -U corporate_user -d corporate

В приглашении psql выполните команду \password app_reader, затем \password grafana_reader. Для каждого пользователя введите пароль, совпадающий с локальным .env. Завершите сеанс командой \q.

## Подключение сервисов

Docker Compose передает приложению учетную запись app_reader, Grafana — grafana_reader. Airflow продолжает использовать corporate_user для совместимости с предыдущими работами; это известное ограничение учебной конфигурации.

Пересоздайте приложение и Grafana после обновления .env и создания ролей:

    docker compose up -d --build app grafana

В Grafana используйте Connections → Data sources → Corporate PostgreSQL → Save & test. Для проверки чтения используйте Explore:

    SELECT city, COUNT(*) AS company_count
    FROM companies
    GROUP BY city;

Для безопасной проверки отказа в изменении данных используйте запрос, который не изменит строк:

    UPDATE companies SET employees = employees WHERE id = -1;

Учетная запись должна получить отказ в UPDATE, а Dashboard продолжить отображать данные.

## Kubernetes

Deployment получает DB_USER и DB_PASSWORD через Secret с именем corporate-db-secret. Создайте локальный файл kubernetes/app-secret.local.yaml по шаблону kubernetes/app-secret.example.yaml, укажите пароль app_reader и примените:

    kubectl apply -f kubernetes/app-secret.local.yaml
    kubectl apply -f kubernetes/deployment.yaml
    kubectl rollout status deployment/corporate-data-deployment
    kubectl get pods

Файл app-secret.local.yaml игнорируется Git и не должен публиковаться. Kubernetes Secret отделяет значение от Deployment, но его содержимое не следует считать автоматически зашифрованным.

## Проверка и ограничения

Пошаговые проверки и таблица фактических результатов находятся в security/security-test-report.md. Результаты нужно заполнить после выполнения локальных команд; документация не является доказательством запуска.

Текущая конфигурация не переводит Airflow на отдельную роль и не обеспечивает шифрование секретов, TLS, сетевые ограничения или централизованный аудит. Для промышленной среды необходимы дополнительные меры защиты.
