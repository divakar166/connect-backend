# Connect Job Portal - Django Backend

A Django REST API backend for the Connect Job Portal application with PostgreSQL (Neon DB) database.

## Features

- **Authentication System**
  - Developer registration and login with JWT
  - Recruiter registration and login with JWT
  - Email verification system
  - Secure password hashing

- **Job Management**
  - Create, read, update, and delete jobs
  - Job filtering by recruiter
  - Latest jobs endpoint
  - Job statistics (active/expired counts)
  - Authorization checks for job ownership

## Tech Stack

- Django 5.0+
- Django REST Framework
- PostgreSQL (Neon DB)
- JWT Authentication (Simple JWT)
- CORS Headers
- Brevo SMTP for emails

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Environment Configuration

Create a `.env` file in the root directory (use `.env.example` as template):

```env
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Neon DB PostgreSQL Connection
DATABASE_URL=postgresql://user:password@host/database

# Brevo SMTP Settings
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp-relay.brevo.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-brevo-email@example.com
EMAIL_HOST_PASSWORD=your-brevo-smtp-key

# Frontend URL
FRONTEND_URL=http://localhost:3000

# CORS
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

### 3. Database Setup

Run migrations to create database tables:

```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Run Development Server

```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000`

## API Endpoints

### Authentication

#### Developer Endpoints

- `POST /api/developer/register/` - Register a new developer
- `POST /api/developer/login/` - Login developer
- `POST /api/developer/verify-token/` - Verify email token

#### Recruiter Endpoints

- `POST /api/recruiter/register/` - Register a new recruiter
- `POST /api/recruiter/login/` - Login recruiter
- `POST /api/recruiter/verify-token/` - Verify email token

### Job Management

- `POST /api/jobs/add-job` - Create a new job (requires auth)
- `GET /api/jobs` - Get all jobs (public)
- `GET /api/jobs/recruiter` - Get jobs by authenticated recruiter (requires auth)
- `GET /api/jobs/job-id/:jobId` - Get job by job_id (public)
- `GET /api/jobs/latest` - Get latest 10 jobs (public)
- `GET /api/jobs/recruiter/count` - Get job counts (total, active, expired) (requires auth)
- `PATCH /api/jobs/:id/update/` - Update a job (requires auth & ownership)
- `DELETE /api/jobs/:id/delete/` - Delete a job (requires auth & ownership)

## Authentication

The API uses JWT (JSON Web Tokens) for authentication. Include the token in the Authorization header:

```
Authorization: Bearer <your-jwt-token>
```

## Database Setup (Neon DB)

1. Create a free account at [neon.tech](https://neon.tech)
2. Create a new project
3. Copy the connection string
4. Add it to your `.env` file as `DATABASE_URL`

## Email Setup (Brevo)

1. Create a free account at [brevo.com](https://www.brevo.com)
2. Go to SMTP & API settings
3. Create a new SMTP key
4. Add credentials to your `.env` file

## Development

### Running Tests

```bash
python manage.py test
```

### Creating Superuser

```bash
python manage.py createsuperuser
```

### Database Shell

```bash
python manage.py dbshell
```

## Project Structure

```
connect-backend/
├── config/              # Project configuration
│   ├── settings.py      # Django settings
│   ├── urls.py          # Main URL routing
│   └── wsgi.py          # WSGI config
├── authentication/      # Authentication app
│   ├── models.py        # Developer & Recruiter models
│   ├── views.py         # Auth endpoints
│   ├── serializers.py   # Data validation
│   └── utils.py         # Helper functions
├── jobs/                # Jobs app
│   ├── models.py        # Job model
│   ├── views.py         # Job endpoints
│   └── serializers.py   # Data validation
├── manage.py            # Django management script
├── requirements.txt     # Python dependencies
└── .env                 # Environment variables
```
