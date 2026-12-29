# SmartHire – Smart Recruitment Management System

SmartHire is a web-based recruitment management platform developed using Python Flask and MySQL. It connects recruiters and job candidates through a centralized platform where recruiters can manage job postings and applications, while candidates can explore opportunities and track their application status.

## Live Preview

🚀 **Try SmartHire here:** [SmartHire – Live Demo](https://smarthire-production-d97152e7.up.railway.app/)

## Features

### Candidate
- User registration and secure login.
- Candidate dashboard.
- Browse and search job opportunities.
- Filter jobs by company, location, and job type.
- Apply for available jobs.
- Track application status.
- Update profile information.
- Upload and download resumes in PDF format.

### Recruiter
- Recruiter registration and secure login.
- Recruiter dashboard.
- Create, edit, and delete job postings.
- Activate or deactivate job listings.
- View candidates who applied for jobs.
- Download candidate resumes.
- Update application status, including Shortlisted, Rejected, and Selected.

### Security and Validation
- Password hashing.
- Role-based access control.
- Login-protected routes.
- CSRF protection for forms.
- Duplicate application prevention.
- Input validation.
- PDF file validation.
- 5 MB upload limit.
- Session security settings.
- Authorization checks to prevent unauthorized access.

## Technology Stack

| Category | Technologies |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, Flask |
| Database | MySQL |
| ORM | Flask-SQLAlchemy |
| Authentication | Flask-Login |
| Security | Flask-WTF, CSRF Protection |
| Database Driver | PyMySQL |
| Environment Management | python-dotenv |
| Development Tool | Visual Studio Code |

## Project Structure

```text
smart-recruitment-system/
│
├── app/
│   ├── __init__.py
│   ├── models.py
│   ├── routes.py
│   ├── templates/
│   ├── static/
│   │   ├── css/
│   │   ├── js/
│   │   └── images/
│   └── uploads/
│
├── venv/
├── run.py
├── config.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## Installation and Setup

## Railway Deployment

Use the Railway MySQL service's **internal** connection values in the SmartHire
application service. The variable references below assume the database service
is named `MySQL`; replace that service name if yours is different.

```ini
DB_HOST=${{MySQL.MYSQLHOST}}
DB_PORT=${{MySQL.MYSQLPORT}}
DB_USER=${{MySQL.MYSQLUSER}}
DB_PASSWORD=${{MySQL.MYSQLPASSWORD}}
DB_NAME=${{MySQL.MYSQLDATABASE}}
SECRET_KEY=<a long randomly generated secret>
```

The application also reads Railway's native `MYSQLHOST`, `MYSQLPORT`,
`MYSQLUSER`, `MYSQLPASSWORD`, and `MYSQLDATABASE` variables if the corresponding
`DB_*` variable is missing or blank. A blank port safely falls back to `3306`.
Generate `SECRET_KEY` with `python -c "import secrets; print(secrets.token_hex(32))"`
and set it only in Railway's service variables; do not commit the value.

Set the application service start command to:

```bash
gunicorn run:app --bind 0.0.0.0:$PORT
```

`run.py` imports all models and calls `db.create_all()` before Gunicorn serves
requests, creating missing tables on startup. This does not migrate changes to
existing schemas; use a migration tool before making schema changes after the
first deployment.

Resume uploads need persistent storage. Add a Railway Volume to the SmartHire
service mounted at `/data`, then set:

```ini
UPLOAD_FOLDER=/data/uploads
```

The app creates the `uploads` directory when a resume is saved. Without a
mounted volume, uploaded resumes can disappear when Railway replaces the
service container.

### 1. Clone the Repository

```bash
git clone https://github.com/udayreddy-86/smarthire.git
cd smarthire
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

### 3. Activate the Virtual Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure MySQL

Create a MySQL database:

```sql
CREATE DATABASE smarthire_db;
```

Create a `.env` file in the project root directory:

```env
SECRET_KEY=replace_with_a_secure_random_secret
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_HOST=localhost
DB_PORT=3306
DB_NAME=smarthire_db
```

Use your own MySQL credentials. Never upload the `.env` file to GitHub.

### 6. Run the Application

```bash
python run.py
```

Open your browser:

```text
http://127.0.0.1:5000/
```

## Database Models

The application uses three primary database models:

- **User:** Stores candidate and recruiter account information.
- **Job:** Stores job postings and recruiter ownership.
- **Application:** Stores candidate applications and their current status.

## Testing

The following functionality has been manually tested:

- Candidate and recruiter registration and login.
- Job creation, editing, deletion, and activation.
- Job searching and filtering.
- Job applications and duplicate application prevention.
- Application status updates.
- Candidate profile updates and resume uploads.
- Recruiter resume downloads.
- Role-based authorization.
- CSRF protection and logout.
- Input validation and file upload restrictions.
- Responsive interface testing.

## Future Enhancements

- Email notifications for application updates.
- Advanced job recommendations.
- Recruiter analytics and reporting.
- Resume parsing and skill matching.
- Deployment to a cloud hosting platform.

## Author

**Nalimela Uday Reddy**

B.Tech Graduate | 2025

Skills: Python | JavaScript | HTML | CSS | SQL
