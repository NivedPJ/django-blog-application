# Django Blog Application

A dynamic blog application developed using Python and Django. Users can create, manage, search and explore blog posts through a web interface.

## Features

- User registration and authentication
- User profile management
- Create, edit and manage blog posts
- Draft and published posts
- Blog categories
- Search functionality
- Comments
- Pagination
- Password change and reset

## Technologies Used

- Python 3.14
- Django 6.0.8
- SQLite
- HTML
- CSS
- Bootstrap
- Pillow
- python-dotenv

## Project Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd blog_project
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

Windows:

```bash
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the same directory as `manage.py`.

Add:

```env
DJANGO_SECRET_KEY=your_secret_key_here
```

Generate your own secret key before running the project.

### 6. Apply database migrations

```bash
python manage.py migrate
```

### 7. Run the development server

```bash
python manage.py runserver
```

Open:

http://127.0.0.1:8000/

## Developer

Nived P J

Python and Django Developer