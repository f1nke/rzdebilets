# РЖД Билеты — учебный проект на Django

## Запуск
1. Установите Python 3.10+.
2. Откройте терминал в папке проекта.
3. Создайте виртуальное окружение:
   - Windows: `py -m venv venv` и `venv\\Scripts\\activate`
   - macOS/Linux: `python3 -m venv venv` и `source venv/bin/activate`
4. Установите зависимости: `pip install -r requirements.txt`
5. Создайте таблицы: `python manage.py migrate`
6. (Необязательно) Создайте администратора: `python manage.py createsuperuser`
7. Запустите сайт: `python manage.py runserver`
8. Откройте http://127.0.0.1:8000/

## Страницы
- `/` — главная и поиск поездов
- `/trains/` — расписание
- `/register/` — регистрация
- `/login/` — вход
- `/account/` — личный кабинет
- `/admin/` — административная панель Django

## Важно
Это демонстрационный учебный проект. Данные поездов и цены тестовые.
Сайт не подключён к РЖД, не продаёт реальные билеты и не принимает оплату.
