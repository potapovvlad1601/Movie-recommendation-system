# Movie Recommendation System

Веб-приложение для поиска фильмов, ведения личной библиотеки и получения персональных рекомендаций. Клиентская часть написана на React, серверная — на FastAPI. Сведения о фильмах, поисковая выдача и похожие фильмы загружаются из [TMDB](https://www.themoviedb.org/).

## Возможности

- просмотр популярных фильмов, поиск, страница фильма и похожие фильмы;
- регистрация и вход по JWT-токену;
- личная библиотека: избранное, список «посмотреть позже» и оценки от 1 до 10;
- персональные рекомендации на основе избранных фильмов и оценок выше 7;
- исключение из рекомендаций фильмов, с которыми пользователь уже взаимодействовал;
- автоматическая очистка записи из библиотеки, если фильм убран из избранного и списка просмотра и у него нет оценки.

## Стек

| Часть | Технологии |
| --- | --- |
| Frontend | React 19, React Router, TanStack Query, Vite, ESLint |
| Backend | Python, FastAPI, SQLAlchemy, Alembic, Pydantic |
| База данных | PostgreSQL |
| Внешний сервис | TMDB API |
| Авторизация | JWT, `pwdlib` для хеширования паролей |

## Структура проекта

```text
.
├── backend/
│   ├── app/
│   │   ├── api/          # HTTP-маршруты
│   │   ├── core/         # конфигурация, БД и JWT
│   │   ├── models/       # SQLAlchemy-модели
│   │   ├── schemas/      # Pydantic-схемы
│   │   └── services/     # интеграция с TMDB
│   ├── alembic/          # миграции PostgreSQL
│   └── tests/            # тесты схем и безопасности
└── frontend/
    └── src/              # React-приложение
```

## Предварительные требования

- Python 3.12 или новее;
- Node.js 20 или новее и npm;
- PostgreSQL;
- токен доступа к TMDB API (Bearer Token).

## Быстрый запуск

### 1. Подготовить PostgreSQL

Создайте базу данных:

```powershell
psql -U postgres -c "CREATE DATABASE movie_recommendation;"
```

Строка подключения сейчас задана в двух местах: `backend/app/core/database.py` и `backend/alembic.ini`. Укажите в обоих файлах свои реквизиты в формате:

```text
postgresql+psycopg2://<user>:<password>@localhost:5432/movie_recommendation
```

### 2. Настроить переменные окружения backend

В каталоге `backend` создайте файл `.env`:

```dotenv
SECRET_KEY=replace-with-a-long-random-secret
TMDB_API_TOKEN=your_tmdb_bearer_token
# Необязательно: значение по умолчанию уже задано в приложении
TMDB_BASE_URL=https://api.themoviedb.org/3
```

`SECRET_KEY` используется для подписи JWT. `TMDB_API_TOKEN` — именно Bearer Token из настроек API TMDB; не добавляйте этот файл в репозиторий.

### 3. Запустить backend

В текущей версии `backend/requirements.txt` пустой, поэтому перед первым запуском установите используемые зависимости:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install fastapi "uvicorn[standard]" sqlalchemy psycopg2-binary alembic pydantic-settings PyJWT pwdlib httpx email-validator pytest
alembic upgrade head
python -m uvicorn app.main:app --reload
```

API будет доступен по адресу `http://127.0.0.1:8000`. Интерактивная документация FastAPI: `http://127.0.0.1:8000/docs`.

### 4. Запустить frontend

Откройте второй терминал из корня проекта:

```powershell
cd frontend
npm ci
npm run dev
```

Vite выведет адрес приложения; обычно это `http://localhost:5173`. Этот адрес уже разрешён CORS-настройками backend.

## API

Не защищённые маршруты:

| Метод | Маршрут | Назначение |
| --- | --- | --- |
| `GET` | `/api/health` | Проверка работоспособности API |
| `GET` | `/api/health/db` | Проверка соединения с базой данных |
| `POST` | `/api/auth/register` | Регистрация пользователя |
| `POST` | `/api/auth/login` | Вход и получение JWT |
| `GET` | `/api/movies?page=1` | Популярные фильмы TMDB |
| `GET` | `/api/movies/search?query=...` | Поиск фильмов |
| `GET` | `/api/movies/{movie_id}` | Подробности фильма и съёмочная группа |
| `GET` | `/api/movies/{movie_id}/similar?page=1` | Похожие фильмы |
| `GET` | `/api/movies/{movie_id}/recommendations` | Рекомендации по конкретному фильму |

Маршруты ниже требуют заголовок `Authorization: Bearer <access_token>`:

| Метод | Маршрут | Назначение |
| --- | --- | --- |
| `GET` | `/api/auth/me` | Данные текущего пользователя |
| `GET` | `/api/movies/recommendations?limit=10` | Персональные рекомендации, от 1 до 50 результатов |
| `GET` / `POST` / `DELETE` | `/api/users/me/favorites` / `/favorites/{movie_id}` | Получить, добавить или удалить избранное |
| `GET` / `POST` / `DELETE` | `/api/users/me/watchlist` / `/watchlist/{movie_id}` | Получить, добавить или удалить список просмотра |
| `GET` / `PUT` / `DELETE` | `/api/users/me/ratings` / `/ratings/{movie_id}` | Получить, установить или удалить оценку |

Для установки оценки передайте JSON:

```json
{ "rating": 8 }
```

Допустимый диапазон — от 1 до 10. У одного пользователя может быть только одна запись для конкретного фильма, но в ней одновременно могут храниться признак избранного, признак списка просмотра и оценка.

## Как формируются персональные рекомендации

1. Backend берёт фильмы пользователя, которые добавлены в избранное или получили оценку выше 7.
2. Для каждого такого фильма запрашивает рекомендации TMDB.
3. Исключает фильмы, уже добавленные пользователем в любую часть личной библиотеки.
4. Объединяет совпадающие рекомендации и сортирует их по числу совпадений, затем по рейтингу TMDB.

Если у пользователя ещё нет избранных фильмов и оценок выше 7, endpoint вернёт пустой список.

## Тесты и проверка качества

Из каталога `backend`:

```powershell
pytest
```

Из каталога `frontend`:

```powershell
npm run lint
npm run build
```

## Важные замечания

- Учётные данные PostgreSQL пока находятся в исходных файлах, а не в `.env`. Перед публикацией или развёртыванием перенесите строку подключения в переменную окружения и удалите реальные пароль и токены из истории Git.
- Frontend обращается к API по адресу `http://127.0.0.1:8000`; он задан в `frontend/src/services/api.js`. Для другого окружения измените этот адрес или вынесите его в переменную Vite.
- Данные о фильмах не копируются в базу приложения: PostgreSQL хранит идентификатор TMDB и пользовательские действия, а названия для избранного и списка просмотра подгружаются из TMDB.
