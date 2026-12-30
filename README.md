# KE Candles

Пробная версия онлайн-магазина ароматических свечей: каталог, страница свечи, корзина и заказ через Telegram.
Языки: узбекский, русский, английский. Темы: светлая и тёмная.

Устройство проекта описано в [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Запуск

Нужен Python 3.11 или новее. Команды для PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements\dev.txt
Copy-Item .env.example .env      # затем заполните SECRET_KEY и данные администратора
.venv\Scripts\python manage.py migrate
.venv\Scripts\python manage.py seed_demo
.venv\Scripts\python manage.py createsuperuser --noinput
.venv\Scripts\python manage.py runserver
```

Сайт: http://127.0.0.1:8000, админка: http://127.0.0.1:8000/admin/ (логин и пароль берутся из `.env`).

Ключ для `SECRET_KEY`:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

## Что где менять

| Задача | Где |
|---|---|
| Товары, цены, фото, варианты | Админка → Каталог |
| Приветствие, «О нас», доставка, Telegram, снег | Админка → Настройки сайта |
| Пламя на фото | Товар → Фото → «Фитиль, %» (отступ слева и сверху) |
| Массовая правка | Товары → Экспорт, правка в Excel, Импорт |
| Кто что изменил | Админка → Записи в журнале |
| Тексты кнопок | `locale/<язык>/LC_MESSAGES/django.po`, затем `manage.py compilemessages` |
| Цвета и шрифты | `static/css/tokens.css` |

## Тесты

```powershell
.venv\Scripts\python manage.py test tests --parallel 4
```

## Публикация

1. В `.env`: `DJANGO_SETTINGS_MODULE=config.settings.prod`, `SECRET_KEY`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS=https://ваш-домен`, свой `ADMIN_URL`.
2. `manage.py migrate` и `manage.py collectstatic`.
3. Запустите `config.wsgi` за nginx с HTTPS. nginx должен отдавать `/media/`, сам выставлять `X-Forwarded-Proto` и `X-Forwarded-For` и не пропускать эти заголовки от клиента.

Шрифты Prata, Golos Text и Marck Script распространяются по лицензии SIL Open Font License.

### Фото вариантов

Фото аромата загружается в админке: Варианты → аромат → Фото. Команда `manage.py add_scent_photos` добавляет демо-фото ароматам без снимка, загруженные вами фото она не меняет.

### PythonAnywhere

Бесплатного тарифа хватает. В консоли Bash:

```bash
git clone https://github.com/JohaJST/candle-shop.git && cd candle-shop
bash deploy/pythonanywhere.sh
```

Скрипт ставит зависимости, создаёт `.env` со случайными ключом и паролем администратора, готовит базу и статику. Повторный запуск обновляет сайт и не трогает `.env`, базу и фото. Во вкладке Web укажите:

| Поле | Значение |
|---|---|
| Virtualenv | `/home/ИМЯ/candle-shop/.venv` |
| WSGI-файл | текст из `deploy/pythonanywhere_wsgi.py` |
| Static files | `/static/` → `/home/ИМЯ/candle-shop/staticfiles`, `/media/` → `/home/ИМЯ/candle-shop/media` |
| Force HTTPS | включено |
