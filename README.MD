# 📌 Доска объявлений

Проект на Django 4.2 — учебная доска объявлений с авторизацией, капчей и комментариями.

## 🚀 Функционал
- Регистрация / вход (с капчей)
- Управление профилем
- Создание и просмотр объявлений
- Категории и подкатегории
- Комментарии под объявлениями
- Bootstrap-оформление

## 🛠️ Технологии
- Python 3.12
- Django 4.2
- Bootstrap 5
- SQLite (по умолчанию)

## ▶️ Запуск
```bash
git clone https://github.com/username/bboard.git
cd bboard
pip install -r requirements.txt
python bboard/manage.py migrate
python bboard/manage.py createsuperuser
python bboard/manage.py runserver 
```

## 💻Просмотр страницы
http://127.0.0.1:8000/
