# People Manager: HTML, JavaScript, Python, and MySQL

People Manager is a small full-stack CRUD application for keeping a directory of people. Its single-page HTML/CSS/JavaScript interface sends JSON requests to a Flask REST API. Flask validates each request and runs parameterized queries against a MySQL database.

The app supports creating, listing, searching, updating, and deleting records. Passwords are stored as Werkzeug hashes and are never included in API responses. This project is for learning and demonstration; it does not implement login or access control.

## Features

- Single-page interface served by Flask; no separate frontend server is required.
- REST API for create, read, update, and delete operations.
- Browser-side search by name or email.
- Server-side validation and user-friendly JSON errors.
- Parameterized SQL queries and unique email addresses.
- Password hashing with Werkzeug.
- Unit tests for page routes and request validation that do not require a running MySQL server.

## Technology

- Python 3.10 or newer
- Flask 3.x
- MySQL Server 8 or newer
- `mysql-connector-python`
- `python-dotenv`
- HTML, CSS, and vanilla JavaScript

## Project layout

```text
app.py                         Flask application and REST API
schema.sql                     Creates the crud database and users table
requirements.txt               Python package dependencies
.env.example                   Example local database settings
templates/index.html           Single-page interface
static/app.js                  Browser API calls and UI behavior
static/style.css               Page styles
static/favicon.svg             Browser icon
tests/test_app.py              Route and input validation tests
docs/project-interview-qa.md   Questions and answers about this project
docs/python-fullstack-interview-qa.md
                               General Python/full-stack interview prep
```

## Installation

### 1. Get the project and open its folder

Open PowerShell and change to the project directory:

```powershell
cd C:\path\to\CRUD-tasks-using-html-js-python-mysql-without-AI
```

If you already have the project open in VS Code, open its integrated terminal with **Terminal > New Terminal**.

### 2. Install and start MySQL

Install MySQL Server 8 or newer and make sure its service is running. You will need a MySQL account that can create a database and table for the initial setup.

Create the schema using either option:

**MySQL command-line client**

In PowerShell, start the MySQL client:

```powershell
mysql -u root -p
```

At the `mysql>` prompt, run `SOURCE` with the full path to this project's schema file. MySQL accepts forward slashes in this path on Windows:

```sql
SOURCE C:/path/to/CRUD-tasks-using-html-js-python-mysql-without-AI/schema.sql;
```

For example:

```sql
SOURCE C:/Users/YourName/CRUD-tasks-using-html-js-python-mysql-without-AI/schema.sql;
```

Then verify the table was created:

```sql
USE crud;
SHOW TABLES;
DESCRIBE users;
EXIT;
```

**MySQL Workbench**

Open `schema.sql` in MySQL Workbench, connect to your local server, and execute the script. It creates the `crud` database and `users` table.

The table definition is:

```sql
CREATE TABLE IF NOT EXISTS users (
    id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    firstname VARCHAR(100) NOT NULL,
    lastName VARCHAR(100) NOT NULL,
    emailId VARCHAR(255) NOT NULL UNIQUE,
    `password` VARCHAR(255) NOT NULL
);
```

### 3. Create a Python virtual environment and install dependencies

From the project directory in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install --upgrade pip
py -m pip install -r requirements.txt
```

If PowerShell blocks activation scripts, allow activation for the current terminal only, then activate:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Alternatively, in Command Prompt:

```bat
.venv\Scripts\activate.bat
py -m pip install -r requirements.txt
```

### 4. Configure the database connection

Copy the example configuration to `.env`:

```powershell
Copy-Item .env.example .env
```

Open `.env` and set values that match your MySQL installation:

```dotenv
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=crud
APP_PORT=5000
```

Replace `your_mysql_password` with the password for the selected MySQL account. If the account has no password, leave the value empty:

```dotenv
DB_PASSWORD=
```

`.env` is local configuration and is ignored by Git. Do not commit credentials. The app loads it with `python-dotenv`; `app.py` defaults to `localhost`, port `3306`, user `root`, an empty password, database `crud`, and app port `5000` if a setting is absent.

You can test the database settings before starting the server:

```powershell
py -c "from app import get_connection; c=get_connection(); print('MySQL Connected Successfully'); c.close()"
```

### 5. Start and open the app

From the project directory:

```powershell
py app.py
```

Open [http://127.0.0.1:5000/](http://127.0.0.1:5000/) in your browser. Keep the terminal open while using the app. Stop the development server with **Ctrl+C**.

The server binds to `127.0.0.1` and uses `APP_PORT` (default `5000`). If you change `APP_PORT`, use that port in the browser URL.

## How the application works

1. Flask serves `templates/index.html` and the static CSS and JavaScript.
2. `static/app.js` loads the directory with `GET /api/users`.
3. When the form is submitted, JavaScript reads its values, serializes them as JSON, and sends a `POST` (new person) or `PUT` (edit) request.
4. Flask validates the JSON body, hashes a supplied password, and executes a parameterized MySQL statement.
5. On successful writes, Flask commits the transaction. The browser reloads the list from the API and renders the result.
6. Delete uses `DELETE /api/users/<id>`; search filters the records already loaded in the browser.

The UI request helper checks HTTP status codes and displays API errors on the page. Search is client-side; it does not send a database query on every keystroke.

### Example: database connection

The app reads settings from environment variables, which `python-dotenv` populates from `.env`:

```python
def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "crud"),
    )
```

### Example: create endpoint

The create route validates the input, uses `%s` placeholders rather than building SQL with user input, hashes the password, and commits the insert:

```python
cursor.execute(
    "INSERT INTO users (firstname, lastName, emailId, `password`) "
    "VALUES (%s, %s, %s, %s)",
    (
        data["firstname"],
        data["lastName"],
        data["emailId"],
        generate_password_hash(data["password"]),
    ),
)
connection.commit()
```

The password is hashed because a stored password should not be recoverable as plain text. The application currently does not authenticate users or verify passwords for login.

## REST API

All API responses use JSON. The list and detail endpoints omit the password column.

| Method | URL | Purpose |
| --- | --- | --- |
| `GET` | `/api/users` | List people |
| `GET` | `/api/users/<id>` | Read one person |
| `POST` | `/api/users` | Create a person |
| `PUT` | `/api/users/<id>` | Update a person's details; a non-empty password changes their stored hash |
| `DELETE` | `/api/users/<id>` | Delete a person |

### Example: create a record with PowerShell

Keep the Flask server running in one terminal. In a second PowerShell terminal, send a JSON request:

```powershell
$body = @{
    firstname = "Jamie"
    lastName  = "Parker"
    emailId   = "jamie@example.com"
    password  = "choose-a-password"
} | ConvertTo-Json

Invoke-RestMethod `
    -Uri "http://127.0.0.1:5000/api/users" `
    -Method Post `
    -ContentType "application/json" `
    -Body $body
```

Expected successful response:

```json
{
  "id": 1,
  "message": "User created."
}
```

IDs depend on the existing database contents. To list records:

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:5000/api/users"
```

To confirm records directly in MySQL:

```sql
USE crud;
SELECT id, firstname, lastName, emailId FROM users ORDER BY id DESC;
```

### Validation and error responses

| Status | Meaning |
| --- | --- |
| `201` | Record created |
| `200` | Read, update, or delete succeeded |
| `400` | Request body is not valid JSON or required fields are invalid |
| `404` | Requested record or API route does not exist |
| `405` | HTTP method is not supported for that route |
| `409` | Email address is already in use |
| `503` | Database connection or query failed |

The email check in this learning project is intentionally basic: the server checks that an email is text, non-empty, and contains `@`. The database unique constraint prevents duplicate email addresses.

## Run the tests

With the virtual environment active and from the project directory:

```powershell
py -m unittest discover
```

The tests cover page and error routes, malformed JSON, and rejection of invalid create data before database access. They do not require a live MySQL server and do not test database CRUD integration.

## Troubleshooting

- **`Unknown database 'crud'`:** execute `schema.sql` in MySQL Workbench or from the MySQL client, then check `DB_NAME=crud` in `.env`.
- **`Access denied for user`:** check `DB_USER` and `DB_PASSWORD` in `.env`, and confirm that the MySQL account is enabled for the configured host.
- **Connection refused or timed out:** confirm that MySQL Server is installed, running, and listening at `DB_HOST` and `DB_PORT`.
- **The API returns `503`:** check the Flask terminal for the logged MySQL error, then verify the database/table and `.env` values.
- **A person appears in the UI but does not persist:** verify the submit request succeeded, check the page's feedback message and browser developer tools' Network tab, and query the same `DB_NAME` configured in `.env`.
- **A duplicate email returns `409`:** each email address must be unique.
- **PowerShell will not activate `.venv`:** use the process-scoped execution-policy command above or activate the environment from Command Prompt.
- **Port `5000` is already in use:** set `APP_PORT` in `.env` to another available port and open that port in the browser.

## Limitations and production considerations

This application is a learning project and does not provide authentication, authorization, CSRF protections, rate limiting, or production deployment configuration. It binds to localhost and uses Flask's development server. Before deployment, add appropriate security controls, use a production WSGI server and HTTPS, manage secrets securely, and configure database permissions and backups. Do not expose this development app directly to the public internet.

## Interview preparation

- [Project interview questions and answers](docs/project-interview-qa.md)
- [Python full-stack interview questions and answers](docs/python-fullstack-interview-qa.md)
