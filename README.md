# Система аутентификации и авторизации

Backend-система собственной аутентификации и авторизации на Django + DRF. Коробочный Django Auth не используется: пароли, JWT, модель пользователя и проверка прав реализованы с нуля.

---

## Стек

| Компонент | Версия |
|-----------|--------|
| Python | 3.14 |
| Django | 4.2 |
| Django REST Framework | 3.15 |
| PostgreSQL | 18 |
| bcrypt | 4.1 |
| PyJWT | 2.8 |
| psycopg2-binary | 2.9.12 |

---

## Установка и запуск

```bash
pip install -r requirements.txt
```

**Настройка БД.** Параметры подключения захардкожены в `config/settings.py` — это тестовый проект, секреты в коде намеренно:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'auth_db',
        'USER': 'postgres',
        'PASSWORD': 'postgres',
        'HOST': 'localhost',
        'PORT': '5433',
    }
}
```

Создайте базу `auth_db` в PostgreSQL, затем:

```bash
python manage.py migrate        # применить миграции
python manage.py seed           # заполнить тестовыми данными
python manage.py runserver      # запустить сервер
```

**Тестовые пользователи** (пароль у всех — `pass12345`):

| Email | Роль |
|-------|------|
| admin@test.com | admin |
| manager@test.com | manager |
| user@test.com | user |
| guest@test.com | guest |

---

## Аутентификация

### Хэширование паролей

Пароли хэшируются через **bcrypt** (`accounts/security.py`). В БД хранится только хэш (`password_hash`), исходный пароль нигде не сохраняется.

### JWT

При успешном логине сервер выдаёт **JWT** (алгоритм HS256). Payload токена:

```json
{
  "user_id": 1,
  "iat": 1700000000,
  "exp": 1700003600
}
```

Срок действия — **60 минут** (`JWT_EXPIRE_MINUTES` в `settings.py`). Токен передаётся в каждом запросе:

```
Authorization: Bearer <token>
```

### Middleware

`JWTAuthMiddleware` (`accounts/middleware.py`) выполняется на каждом запросе:

1. Читает заголовок `Authorization: Bearer <token>`
2. Декодирует и проверяет JWT через PyJWT
3. Ищет пользователя: `User.objects.filter(id=user_id, is_active=True).first()`
4. Устанавливает `request.user = user` (или `None`, если токен невалиден / пользователь не найден)

### Logout

Logout **stateless**: сервер не хранит список активных токенов, поэтому при выходе клиент просто выбрасывает токен на своей стороне. Токен остаётся криптографически валидным до истечения `exp`, но если пользователь деактивирован — middleware его не пропустит (фильтр `is_active=True`).

### Мягкое удаление

`DELETE /api/auth/profile/delete/` устанавливает `is_active=False`. Последствия:

- все последующие запросы с этим токеном → **401** (middleware не находит пользователя)
- повторный логин → **401** (фильтр `is_active=True` в `login`-view)
- запись в БД сохраняется

---

## Схема управления доступом

### Таблицы

**`accounts_role`** — роли:

| id | name |
|----|------|
| 1 | admin |
| 2 | manager |
| 3 | user |
| 4 | guest |

**`access_businesselement`** — защищаемые бизнес-объекты:

| id | name |
|----|------|
| 1 | products |
| 2 | orders |
| 3 | access_rules |

**`accounts_user`** — пользователи. Ключевые поля: `email`, `password_hash`, `role_id` (FK → Role), `is_active`.

**`access_accessrolerule`** — правила доступа: каждая строка связывает роль с элементом и задаёт 7 булевых флагов:

| Поле | Смысл |
|------|-------|
| `read_permission` | читать свои объекты |
| `read_all_permission` | читать любые объекты |
| `create_permission` | создавать объекты |
| `update_permission` | изменять свои объекты |
| `update_all_permission` | изменять любые объекты |
| `delete_permission` | удалять свои объекты |
| `delete_all_permission` | удалять любые объекты |

### Логика own vs all

Флаги делятся на два уровня:

- **`*_all_permission = True`** — пользователь может выполнять действие над **любым** объектом, независимо от владельца.
- **`*_permission = True`** (без `_all`) — пользователь может выполнять действие только над **своими** объектами: `owner_id == user.id`. Если `owner_id` не передан (например, при получении списка) — разрешаем, возвращая только свои объекты.
- **`create_permission`** — отдельный флаг, не привязан к владельцу (создаваемый объект ещё не существует).

Проверка реализована в `access/permissions.py` → `check_permission()`.

### Матрица прав по ролям

| Роль | Элемент | read | read_all | create | update | update_all | delete | delete_all |
|------|---------|:----:|:--------:|:------:|:------:|:----------:|:------:|:----------:|
| admin | products | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| admin | orders | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| admin | access_rules | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| manager | products | — | ✓ | ✓ | — | ✓ | — | — |
| manager | orders | — | ✓ | — | — | ✓ | — | — |
| manager | access_rules | — | — | — | — | — | — | — |
| user | products | ✓ | — | ✓ | ✓ | — | ✓ | — |
| user | orders | ✓ | — | ✓ | — | — | — | — |
| user | access_rules | — | — | — | — | — | — | — |
| guest | products | ✓ | — | — | — | — | — | — |
| guest | orders | — | — | — | — | — | — | — |
| guest | access_rules | — | — | — | — | — | — | — |

Матрица хранится в БД и изменяется через Admin API в реальном времени — без перезапуска сервера.

---

## Логика ответов

| Код | Ситуация |
|-----|----------|
| **200 / 201** | Запрос выполнен, доступ есть |
| **401** | Токен отсутствует, невалиден или пользователь деактивирован (`is_active=False`) |
| **403** | Пользователь аутентифицирован, но правило доступа запрещает действие |
| **404** | Объект не найден |

---

## Эндпоинты

### Аутентификация (`api/auth/`)

| Метод | Путь | Описание | Доступ |
|-------|------|----------|--------|
| POST | `/api/auth/register/` | Регистрация | все |
| POST | `/api/auth/login/` | Логин, получение JWT | все |
| POST | `/api/auth/logout/` | Logout (stateless) | авторизованный |

### Профиль (`api/auth/profile/`)

| Метод | Путь | Описание | Доступ |
|-------|------|----------|--------|
| GET | `/api/auth/profile/` | Просмотр своего профиля | авторизованный |
| PATCH | `/api/auth/profile/update/` | Обновление профиля | авторизованный |
| DELETE | `/api/auth/profile/delete/` | Мягкое удаление аккаунта | авторизованный |

### Бизнес-объекты (`api/`)

| Метод | Путь | Описание | Доступ |
|-------|------|----------|--------|
| GET | `/api/products/` | Список продуктов | по правилу `products → read[_all]` |
| GET | `/api/products/<pk>/` | Продукт по id | по правилу `products → read[_all]` |
| POST | `/api/products/create/` | Создать продукт | по правилу `products → create` |
| GET | `/api/orders/` | Список заказов | по правилу `orders → read[_all]` |
| GET | `/api/orders/<pk>/` | Заказ по id | по правилу `orders → read[_all]` |

### Admin API (`api/admin/`)

| Метод | Путь | Описание | Доступ |
|-------|------|----------|--------|
| GET | `/api/admin/rules/` | Список всех правил доступа | admin |
| GET | `/api/admin/rules/<pk>/` | Правило по id | admin |
| POST | `/api/admin/rules/create/` | Создать правило | admin |
| PATCH | `/api/admin/rules/<pk>/update/` | Изменить флаги правила | admin |
| DELETE | `/api/admin/rules/<pk>/delete/` | Удалить правило | admin |
