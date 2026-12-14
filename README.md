# Docker: два контейнера и постоянная база данных

Пример системы из двух собственных образов:

- `database` — PostgreSQL; схема создаётся при первом запуске.
- `entrypoint` — HTTP API на FastAPI; читает и записывает записи в базу.
- `database-data` — именованный Docker volume для файлов PostgreSQL.

## Требования

- Docker Desktop или Docker Engine с поддержкой `docker compose`.

## Запуск

Откройте PowerShell в каталоге проекта и выполните:

```powershell
docker compose up --build -d
docker compose ps
```

API будет доступно по адресу <http://localhost:8000>. Интерактивная документация: <http://localhost:8000/docs>.

## Проверка запроса к БД через точку входа

Показать записи, прочитанные API из PostgreSQL:

```powershell
Invoke-RestMethod -Uri "http://localhost:8000/notes"
```

Добавить запись через API:

```powershell
$body = @{ text = "Note added through the API" } | ConvertTo-Json
Invoke-RestMethod -Uri "http://localhost:8000/notes" -Method Post -ContentType "application/json" -Body $body
```

Снова запросить список:

```powershell
Invoke-RestMethod -Uri "http://localhost:8000/notes"
```

Проверка сохранности данных после пересоздания контейнеров:

```powershell
docker compose down
docker compose up -d
Invoke-RestMethod -Uri "http://localhost:8000/notes"
```

Добавленная запись останется, потому что `docker compose down` сохраняет именованный volume. Для полной очистки вместе с данными используйте `docker compose down -v`.

## Сборка и публикация образов в Docker Hub

Замените `YOUR_DOCKERHUB_USERNAME` на свой логин Docker Hub:

```powershell
docker login
$env:DOCKERHUB_USER = "YOUR_DOCKERHUB_USERNAME"
docker build -t "${env:DOCKERHUB_USER}/containerization-demo-db:1.0" ./database
docker build -t "${env:DOCKERHUB_USER}/containerization-demo-api:1.0" ./entrypoint
docker push "${env:DOCKERHUB_USER}/containerization-demo-db:1.0"
docker push "${env:DOCKERHUB_USER}/containerization-demo-api:1.0"
```

Ссылки на образы после публикации:

- [Образ PostgreSQL в Docker Hub](https://hub.docker.com/r/kate837/containerization-demo-db)
- [Образ API в Docker Hub](https://hub.docker.com/r/kate837/containerization-demo-api)

Для запуска опубликованных образов замените `build` в `compose.yaml` на `image` с соответствующим именем и тегом. Docker Hub не доступен из этого подготовительного проекта до входа в аккаунт и публикации образов.

## Остановка

```powershell
docker compose down
```

Данные базы останутся в volume `database-data`. Удалять их следует только командой `docker compose down -v`.

## Примеры выполненных команд
    docker compose up --build -d

![alt text](screenshots/image.png)

    docker compose ps

![alt text](screenshots/image-1.png)

    Invoke-RestMethod -Uri "http://localhost:8000/notes"

![alt text](screenshots/image-2.png)

    $body = @{ text = "Persistence check after restart" } | ConvertTo-Json
    Invoke-RestMethod -Uri "http://localhost:8000/notes" -Method Post -ContentType "application/json" -Body $body

![alt text](screenshots/image-3.png)

    Invoke-RestMethod -Uri "http://localhost:8000/notes"

![alt text](screenshots/image-4.png)

    docker compose down

![alt text](screenshots/image-5.png)

    docker compose up -d

![alt text](screenshots/image-6.png)

    Invoke-RestMethod -Uri "http://localhost:8000/notes"

![alt text](screenshots/image-7.png)