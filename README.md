# NFC Card Project

This is a Django-based platform for managing NFC digital business cards.

## Features
- Admin dashboard for bulk generating card codes.
- User dashboard for personal profile management.
- Public profile templates (Basic, Modern, Creative).
- Card activation flow.

## Getting Started

### Prerequisites
- Python 3.10+
- Django 5.x

### Installation
1. Clone the repository:
   ```bash
   git clone https://github.com/Sanarayyan/NFC_Card.git
   cd NFC_Card
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run migrations:
   ```bash
   python manage.py migrate
   ```
5. Create a superuser:
   ```bash
   python manage.py createsuperuser
   ```
6. Start the development server:
   ```bash
   python manage.py runserver
   ```

## Project Structure
- `config/`: Project configuration and settings.
- `core/`: Main application logic (models, views, admin).
- `templates/`: HTML templates for the application.
