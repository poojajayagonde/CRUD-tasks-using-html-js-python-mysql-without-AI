# People Manager: Project Interview Questions and Answers

These questions focus on the design and implementation in this repository. A good interview answer should distinguish what the current learning project does from what you would add before production.

## Project overview

### 1. What does this project do?

It is a single-page people directory with create, list, search, update, and delete operations. The browser uses HTML, CSS, and vanilla JavaScript; a Flask REST API validates requests and reads or writes records in MySQL.

### 2. Describe the request flow when a new person is added.

The browser handles the form's `submit` event, prevents a full-page navigation, collects the form fields, serializes them as JSON, and sends `POST /api/users` with `fetch`. Flask checks that the JSON body and required text fields are valid, hashes the password, and executes a parameterized `INSERT`. It commits the transaction and returns a `201` response. The JavaScript then reloads the list with `GET /api/users` and renders the records.

### 3. Why is the backend responsible for validation if the HTML form already has `required` fields?

Browser validation improves usability, but a client can be bypassed or modified. The API must validate independently because it can be called by scripts, REST clients, or a modified browser. In this project the server checks JSON type, required strings, and a basic email shape before database access.

### 4. How are CRUD operations represented in the API?

The API uses HTTP methods and resource URLs:

| Operation | Method and URL |
| --- | --- |
| List records | `GET /api/users` |
| Read one record | `GET /api/users/<id>` |
| Create a record | `POST /api/users` |
| Update a record | `PUT /api/users/<id>` |
| Delete a record | `DELETE /api/users/<id>` |

### 5. Why does the API use parameterized SQL?

Placeholders keep data separate from SQL syntax and reduce SQL injection risk. For example:

```python
cursor.execute(
    "SELECT id, firstname FROM users WHERE id = %s",
    (user_id,),
)
```

The connector binds `user_id` as a value. The project avoids constructing SQL by concatenating request data.

### 6. How are passwords handled?

On create, Flask passes the supplied password to Werkzeug's `generate_password_hash` and stores the result rather than the original. The list and detail queries select only public fields and do not return the password column. An update hashes a replacement password only when one is provided.

This project does **not** implement login or password verification. A production authentication system would use a verification function such as Werkzeug's `check_password_hash` and additional authentication protections.

### 7. Why hash a password instead of encrypting it?

Passwords should generally be stored using a slow, salted, one-way password hash. The application needs to verify a password, not recover its original text. Encryption is reversible when its key is available, so it is not the appropriate storage model for login passwords.

### 8. How does the project prevent duplicate email addresses?

The `emailId` column has a database `UNIQUE` constraint. The API maps MySQL duplicate-key error `1062` to HTTP `409 Conflict` and returns a helpful JSON message. Enforcing uniqueness in the database also protects against concurrent requests that might both pass an application-level pre-check.

### 9. Why does the code call `connection.commit()`?

An insert, update, or delete is a database transaction. `commit()` makes the successful changes durable. If a transaction is not committed, the connection may roll back its changes when it closes. The project commits after successful writes and closes the cursor and connection in `finally`.

### 10. What is the purpose of the `finally` block in database routes?

The `finally` block runs whether the query succeeds or raises a database error. It closes the cursor and connection, helping avoid leaked database resources. The helper also checks that the connection is still connected before closing it.

### 11. What HTTP errors can a client expect?

- `400 Bad Request` for invalid input or malformed JSON.
- `404 Not Found` for an unknown API route or missing record.
- `405 Method Not Allowed` when using an unsupported HTTP method.
- `409 Conflict` when the email is already in use.
- `503 Service Unavailable` when a database operation fails.

Successful create returns `201 Created`; successful reads, updates, and deletes return `200 OK`.

### 12. How does the browser handle server errors?

The `requestJson` helper parses JSON and checks `response.ok`. For an unsuccessful response, it raises an error using the API's error message. The form and list code catch that error and display it in the feedback area. After a successful create or update, the browser reloads the list rather than assuming its local copy is authoritative.

### 13. Where does search happen?

Search happens in the browser against the list already loaded into the JavaScript `users` array. The filter checks a lower-cased combination of first name, last name, and email. This is straightforward for a small directory. For large datasets, I would move search, sorting, and pagination to API/database queries.

### 14. How is user-provided text inserted into the page?

The renderer creates DOM nodes and assigns values with `textContent`; it does not interpolate record fields into HTML strings. This avoids treating a name or email as executable markup and helps reduce DOM-based cross-site scripting risk.

### 15. What does the current test suite cover?

The `unittest` tests use Flask's test client to check that the home page and favicon load, unknown routes return the intended responses, and malformed or incomplete create requests are rejected. They do not need a live MySQL server. They do not yet test successful database writes, so database integration tests would be a useful next step.

### 16. What would you improve before deploying this project?

I would add authentication and authorization, CSRF protection where applicable, stronger input validation, integration tests against an isolated test database, database migrations, logging and monitoring, a production WSGI server, HTTPS, secure secret management, least-privilege database credentials, backups, and operational limits such as rate limiting. The current app is a local learning example using Flask's development server.

## Implementation snippets

### Validate the request on the server

The project checks JSON structure and required text fields before opening a database connection:

```python
if not request.is_json:
    return None, (jsonify(error="Send the request body as JSON."), 400)

data = request.get_json(silent=True)
if not isinstance(data, dict):
    return None, (jsonify(error="The JSON body must be an object."), 400)
```

### Create a password hash

```python
from werkzeug.security import generate_password_hash

password_hash = generate_password_hash(data["password"])
```

The hash, not the submitted password, is inserted into the database.

## Suggested project pitch

> I built a small full-stack CRUD directory with a vanilla JavaScript single-page interface, a Flask JSON API, and a MySQL database. The API validates input, uses parameterized SQL, hashes stored passwords, and maps common database failures to HTTP responses. The interface handles asynchronous requests and renders API feedback. The project also includes route/input tests. It is intentionally a learning app and does not claim to provide production authentication or deployment security.