 CareDesk Helpdesk

CareDesk is a small Django-based helpdesk application for creating, organizing, and tracking customer support requests. It provides a focused ticket console where a support team can see the current workload, filter requests, inspect individual tickets, update their status, and remove tickets that are no longer needed.

The project also includes a standalone product portfolio page, `tickets/helpdesk_portfolio.html`, which presents the helpdesk as a complete operations product. It follows the visual style of the existing `flow_calculator.html` page and includes a hero section, product tour, workflow explanation, capabilities, and responsive presentation.

 What the application can do

Ticket dashboard

The main dashboard is available at `/` and gives the team a single view of the support queue. It displays:

- Total number of tickets
- Number of open tickets
- Number of tickets in progress
- Number of resolved tickets
- The current ticket list, ordered newest first
- Ticket title, description, priority, status, and creation date

Search and filtering

The dashboard supports GET-based filtering without requiring a separate search page:

- Search tickets by title
- Filter by `Open`, `In Progress`, or `Resolved` status
- Filter by `Low`, `Medium`, or `High` priority
- Combine search and filters
- Clear all filters and return to the complete queue

Ticket creation

The create-ticket form lets a user enter:

- A title
- A detailed description
- A priority
- A status

Titles and descriptions are trimmed and validated so blank requests cannot be saved. After a successful submission, the user is returned to the dashboard with a confirmation message.

Ticket details and management

Each ticket has a detail page showing its title, description, priority, status, and creation timestamp. From that page, users can:

- Edit the ticket
- Change its priority or status
- Update its title or description
- Delete the ticket after visiting the confirmation page
- Return to the main dashboard

Admin and database

The project uses Django's built-in SQLite database by default. The `Ticket` model stores the support request and is available through Django's admin system once an administrator account has been created.

 Technology

- Python
- Django
- SQLite
- Django templates
- HTML and CSS
- Small vanilla JavaScript enhancements on the portfolio page

The dashboard uses the shared stylesheet at `tickets/static/tickets/css/tickets.css`. The portfolio page is self-contained and has its CSS and JavaScript inside `tickets/helpdesk_portfolio.html`.

 Project structure

text
helpdesk/
├── manage.py                     Django command-line entry point
├── db.sqlite3                    Local SQLite database
├── config/
│   ├── settings.py               Project settings
│   ├── urls.py                   Project URL configuration
│   ├── asgi.py                   ASGI entry point
│   └── wsgi.py                   WSGI entry point
└── tickets/
    ├── models.py                 Ticket database model
    ├── forms.py                  Ticket creation/edit form and validation
    ├── views.py                  Dashboard and ticket operations
    ├── urls.py                   Ticket URL routes
    ├── admin.py                  Django admin registration
    ├── migrations/               Database migrations
    ├── templates/tickets/        Django page templates
    ├── static/tickets/css/       Dashboard stylesheet
    ├── flow_calculator.html      Existing standalone portfolio/tool page
    └── helpdesk_portfolio.html   Helpdesk product portfolio page


 Requirements

- Python 3.10 or newer is recommended.
- Django must be installed.
- No external database is required for local development.

 Start the application locally

Open PowerShell or a terminal in the project directory:

powershell
cd "D:\12-09-2026\Desktop\RMC VBA\helpdesk"


1. Create a virtual environment

powershell
python -m venv .venv


Activate it in PowerShell:

powershell
.\.venv\Scripts\Activate.ps1


If PowerShell blocks script activation, use Command Prompt instead:

bat
.venv\Scripts\activate.bat


2. Install Django

powershell
python -m pip install --upgrade pip
python -m pip install django


3. Apply database migrations

powershell
python manage.py migrate


If the model has changed and a new migration is needed:

powershell
python manage.py makemigrations tickets
python manage.py migrate


4. Start the development server

powershell
python manage.py runserver


Open the application at:

text
http://127.0.0.1:8000/


The development server reloads automatically when Python or template files change. Stop it with `Ctrl+C`.

 Main routes

| URL | Purpose |
|---|---|
| `/` | Ticket dashboard and queue |
| `/create/` | Create a new ticket |
| `/ticket/<id>/` | View one ticket |
| `/ticket/<id>/edit/` | Edit one ticket |
| `/ticket/<id>/delete/` | Confirm and delete one ticket |
| `/admin/` | Django administration site |

The portfolio page is currently a standalone HTML file rather than a Django URL route. To view it directly during development, open `tickets/helpdesk_portfolio.html` in a browser or serve it through a static-file/view route if it needs to be part of the application navigation.

 Create an administrator account

To use the Django admin site:

powershell
python manage.py createsuperuser


Follow the prompts, restart the server if necessary, and visit:

text
http://127.0.0.1:8000/admin/


 Useful Django commands

powershell
 Check the project configuration
python manage.py check

 Show migration status
python manage.py showmigrations

 Create migrations after model changes
python manage.py makemigrations tickets

 Apply migrations
python manage.py migrate

 Run automated tests
python manage.py test

 Open a Django shell
python manage.py shell


 Development notes

This project is currently configured for local development:

- `DEBUG = True` is enabled.
- The secret key is stored directly in `config/settings.py`.
- `ALLOWED_HOSTS` is empty.
- SQLite is used as the database.
- Static files are configured with `STATIC_URL = 'static/'`.

Before deploying to production, move the secret key and other sensitive settings into environment variables, set `DEBUG = False`, configure `ALLOWED_HOSTS`, configure production static-file handling, and use a production-ready database and web server.

 Current model note

The ticket model defines the intended workflow as Open, In Progress, and Resolved. When changing status-related code, keep the spelling consistent across the model choices, views, templates, and filters so that saved values and dashboard counts continue to match.

## License

The CareDesk source code and repository-authored documentation are covered
by the [MIT License](../LICENSE). Redistribution and bundled-application
requirements are described in the [project notice](../NOTICE.md).

## Build and run the Windows executable

From the repository root, install the project requirements and run:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
.\build_executables.ps1
```

This creates `dist/CareDesk.exe`. Double-clicking it starts the local Django server, applies migrations, and opens the dashboard in the default browser at `http://127.0.0.1:8000/`.

The packaged application keeps its writable database in `dist/data/db.sqlite3`. Back up the `data` folder if the Helpdesk records need to be preserved.
