# SocialSphere — Mini Social Media App

A full-stack social media application built with **Django** (backend) and vanilla **HTML/CSS/JavaScript** (frontend).

## Features

- **User Authentication** — Register, login, logout
- **User Profiles** — Bio, avatar, location, website
- **Posts** — Create posts with text and optional images
- **Comments** — Comment on any post
- **Like System** — Like/unlike posts with real-time AJAX updates
- **Follow System** — Follow/unfollow users with AJAX updates
- **Feed** — Personalized feed showing posts from followed users
- **Search** — Search for users and posts
- **Suggested Users** — Discover people to follow

## Tech Stack

| Layer     | Technology        |
|-----------|------------------|
| Backend   | Django 4.2       |
| Database  | SQLite (default) |
| Frontend  | HTML, CSS, JS    |
| Auth      | Django built-in  |

## Setup Instructions

### 1. Clone / Download the project

```bash
cd socialmedia
```

### 2. Create a virtual environment

```bash
python -m venv venv

# On Windows:
venv\Scripts\activate

# On Mac/Linux:
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run database migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create a superuser (admin access)

```bash
python manage.py createsuperuser
```

### 6. Run the development server

```bash
python manage.py runserver
```

### 7. Open in browser

```
http://127.0.0.1:8000/
```

Admin panel: `http://127.0.0.1:8000/admin/`

## Project Structure

```
socialmedia/
├── manage.py
├── requirements.txt
├── README.md
├── db.sqlite3            ← auto-created after migrate
├── media/                ← uploaded images (auto-created)
├── static/
│   ├── css/style.css
│   └── js/main.js
├── templates/
│   ├── base.html
│   ├── home.html
│   ├── profile.html
│   ├── post_detail.html
│   ├── edit_profile.html
│   ├── search.html
│   └── auth/
│       ├── login.html
│       └── register.html
├── social_media/         ← Django project config
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── core/                 ← Main app
    ├── models.py         ← UserProfile, Post, Comment, Like, Follow
    ├── views.py
    ├── urls.py
    ├── forms.py
    ├── admin.py
    └── templatetags/
        └── core_tags.py
```

## Database Models

- **UserProfile** — Extends Django's User model with bio, avatar, location, website
- **Post** — Author, content (500 chars), optional image, timestamps
- **Comment** — Linked to Post and User, content (300 chars)
- **Like** — M2M relationship between User and Post (unique constraint)
- **Follow** — M2M relationship between two Users (unique constraint)

## Notes

- SQLite is used by default — no database setup needed
- Change `SECRET_KEY` in `settings.py` before deploying
- Set `DEBUG = False` in production
- For production, use PostgreSQL and configure `STATIC_ROOT`

---
Built for CodeAlpha Internship Task 2
