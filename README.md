# People Manager: HTML, JavaScript, Python, and MySQL

A small, single-page CRUD app. The HTML/CSS/JavaScript page talks to a Flask REST API; Flask runs simple parameterized MySQL queries against the `crud` database. Create, list, search, update, and delete people without navigating away from the page.

## Requirements

- Python 3.10 or newer
- MySQL Server 8 or newer, running locally or reachable over your network
- A MySQL account allowed to create the `crud` database and table (only needed for initial setup)

## 1. Create the database and table

From the MySQL command line, run the included schema file:

```sql
SOURCE C:/path/to/CRUD-tasks-using-html-js-python-mysql-without-AI/schema.sql;
```

Replace the path with the full path to this project. For example, on Windows:

```sql
SOURCE C:/Users/YourName/CRUD-tasks-using-html-js-python-mysql-without-AI/schema.sql;
```

Or paste the contents of `schema.sql` into MySQL Workbench and execute them. This creates database `crud` and table `users`. The table has the requested `firstname`, `lastName`, `emailId`, and `password` columns, plus an auto-increment `id` primary key. The `password` column contains a Werkzeug password hash, never the original password.

## 2. Configure the app

Open PowerShell in the project folder and create a virtual environment:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell prevents environment activation, use Command Prompt instead:

```bat
.venv\Scripts\activate.bat
```

Install the Python packages:

```powershell
py -m pip install -r requirements.txt
```

Copy `.env.example` to `.env`, then set the MySQL connection values in `.env`:

```text
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=crud
APP_PORT=5000
```

Leave `DB_PASSWORD` empty if your local MySQL account has no password. Keep `.env` private; it is ignored by Git.

## 3. Run

```powershell
py app.py
```

Open **http://127.0.0.1:5000/** in your browser. The app serves the page and API from the same Flask process, so no separate frontend server or redirects are needed. Keep the terminal open while using the app; press `Ctrl+C` to stop it.

## REST API

All API responses use JSON. The page uses these endpoints:

| Method | URL | Purpose |
| --- | --- | --- |
| `GET` | `/api/users` | List people (passwords are never returned) |
| `GET` | `/api/users/<id>` | Read one person |
| `POST` | `/api/users` | Create a person; JSON needs `firstname`, `lastName`, `emailId`, and `password` |
| `PUT` | `/api/users/<id>` | Update a person; send `firstname`, `lastName`, and `emailId`; include `password` only to change it |
| `DELETE` | `/api/users/<id>` | Delete a person |

Example create request:

```json
{
  "firstname": "Jamie",
  "lastName": "Parker",
  "emailId": "jamie@example.com",
  "password": "choose-a-password"
}
```

Use the browser page for CRUD operations, or test the API with a REST client. A duplicate email returns `409`, invalid input returns `400`, missing records/endpoints return `404`, and database connection/query errors return a JSON `503` message.

Run the lightweight route and input checks with:

```powershell
py -m unittest discover
```

## Project files

```text
app.py              Flask app and REST API
schema.sql          Database and table setup
templates/index.html Single-page interface
static/style.css    Page layout and responsive styles
static/app.js       API calls and page interactions
tests/              Small tests that do not need a running MySQL server
.env.example        MySQL settings template
requirements.txt    Python dependencies
```

This is a learning project and does not include user login or access control. Do not expose it directly to the public internet without adding authentication, authorization, HTTPS, and production server configuration.

## Troubleshooting

- **API returns `503` and the terminal says `Unknown database 'crud'`:** run `schema.sql` in MySQL Workbench or from the MySQL command line, then restart the app.
- **MySQL access denied or connection refused:** start MySQL and set `DB_HOST`, `DB_PORT`, `DB_USER`, and `DB_PASSWORD` in `.env`.
- **PowerShell cannot activate `.venv`:** create it with `py -m venv .venv`. If script execution is blocked, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal, then activate it.