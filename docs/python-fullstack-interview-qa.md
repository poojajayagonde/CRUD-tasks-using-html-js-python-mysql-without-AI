# Python Full-Stack Interview Questions and Answers

This guide covers common Python, backend, database, HTTP, browser, testing, and deployment topics. The answers are short interview starting points; expand them with examples from your own experience.

## Python fundamentals

### 1. What are Python's mutable and immutable built-in types?

Mutable objects can be changed in place; common examples include `list`, `dict`, and `set`. Immutable examples include `int`, `float`, `str`, and `tuple`. This distinction matters when passing values to functions and when using values as dictionary keys.

### 2. What is the difference between `==` and `is`?

`==` compares values for equality. `is` checks whether two references point to the exact same object. Use `is None` to test for `None`; do not use `is` as a general replacement for equality.

### 3. What is the mutable default argument pitfall?

Default argument expressions are evaluated once when the function is defined. A list or dictionary default can therefore be shared between calls:

```python
def append_value(value, items=None):
    if items is None:
        items = []
    items.append(value)
    return items
```

Using `None` and creating a fresh list inside the function avoids unintended shared state.

### 4. What is a list comprehension?

A concise way to construct a list from an iterable, optionally filtering values:

```python
active_names = [user.name for user in users if user.active]
```

For large or lazily processed streams, a generator expression may use less memory.

### 5. What is a generator?

A generator produces values lazily, usually with `yield`, rather than building the entire result in memory first. It is useful for large sequences or pipelines where values can be consumed one at a time.

### 6. What is a decorator?

A decorator wraps or modifies a function or class. It is commonly used for cross-cutting behavior such as authorization, caching, or route registration. Flask's `@app.get("/")` is a decorator that registers a view function for a URL and HTTP method.

### 7. How do exceptions work in Python?

Use `try` for operations that may fail, catch only exceptions the code can handle, and use `finally` or a context manager for cleanup. Avoid catching broad exceptions and hiding them. A `with` statement is preferred for resources that implement the context manager protocol.

### 8. What is a virtual environment?

A virtual environment isolates a project's Python packages from other projects and the system installation. It makes dependency installation and local development more reproducible. In this project it is created with `py -m venv .venv`.

### 9. What is the Global Interpreter Lock (GIL)?

In the standard CPython build, the GIL ensures only one thread executes Python bytecode at a time within a process. Threads can still be useful for I/O-bound work because they can wait concurrently. CPU-bound parallel work may benefit from multiprocessing or other approaches; the details depend on the Python implementation and version.

## Web and API fundamentals

### 10. What is the difference between a web server and an application server?

A web server commonly handles HTTP connections, static assets, TLS termination, or reverse proxying. An application server runs the application code and produces responses. In production, a Python WSGI or ASGI server commonly runs the app behind a reverse proxy; Flask's built-in development server is for local development.

### 11. What is REST?

REST is an architectural style for networked applications. In common REST APIs, resources have URLs and HTTP methods express actions, such as `GET` to read, `POST` to create, `PUT` to replace/update, and `DELETE` to remove. A REST-style API also uses appropriate status codes and representations, often JSON.

### 12. What is the difference between `PUT` and `PATCH`?

`PUT` conventionally replaces a resource representation or applies a full update, while `PATCH` applies a partial modification. API behavior should be documented clearly. This project uses `PUT` for its update operation, requiring the person's name and email while allowing the password to be omitted to keep the current one.

### 13. What do common HTTP status codes mean?

- `200 OK`: request succeeded.
- `201 Created`: resource was created.
- `400 Bad Request`: invalid client input.
- `401 Unauthorized`: authentication is needed or invalid.
- `403 Forbidden`: the client is authenticated but not allowed.
- `404 Not Found`: resource or route does not exist.
- `409 Conflict`: request conflicts with resource state, such as a duplicate unique value.
- `500 Internal Server Error`: unexpected server failure.
- `503 Service Unavailable`: service or dependency is temporarily unavailable.

### 14. What is CORS, and when is it needed?

Cross-Origin Resource Sharing is a browser-enforced policy that controls whether a page from one origin can make certain requests to another origin. If frontend and API are served from the same scheme, host, and port—as in this project—cross-origin configuration is not needed. If they are hosted separately, configure the API to allow only the intended frontend origins.

### 15. How should an API validate requests?

Validate on the server: check content type, parse errors, expected shape and types, required values, lengths, and domain constraints. Return a clear client error for invalid input. Client-side checks are useful for user experience but are not a security boundary.

## Databases and security

### 16. What is SQL injection, and how do you prevent it?

SQL injection happens when untrusted input is interpreted as part of a SQL statement. Use parameterized queries or a correctly configured ORM; do not concatenate input into SQL strings. Also enforce least-privilege database permissions and validate inputs for the domain.

### 17. What is a database transaction?

A transaction groups database operations into a unit with defined commit or rollback behavior. ACID describes atomicity, consistency, isolation, and durability. Applications should commit successful writes and roll back failed multi-step operations as appropriate.

### 18. What is the difference between a primary key and a unique constraint?

A primary key identifies each row and must be unique and non-null. A unique constraint prevents duplicate values in one or more columns. A table typically has one primary key, but it can have multiple unique constraints. In this project `id` is the primary key and `emailId` is unique.

### 19. What is an index, and what are its trade-offs?

An index can speed up lookups, filtering, and ordering when it matches query patterns. It takes storage and can slow inserts, updates, and deletes because the index must also be maintained. Indexes should be selected based on measured query needs.

### 20. How should passwords be stored?

Use a dedicated password-hashing algorithm with a unique salt and an appropriate work factor. Do not store plaintext passwords or reversible encryption of passwords. Use the library's password verification helper during login, and support secure password reset and rate limiting in a real authentication system.

### 21. What is the difference between authentication and authorization?

Authentication establishes who the user is. Authorization determines what that authenticated user is permitted to do. Both are required for an application with protected data; a login alone does not ensure users can only access their own records.

### 22. What is XSS, and how can frontend code reduce the risk?

Cross-site scripting occurs when untrusted data is executed as script in a user's browser. Escape output in templates, avoid unsafe HTML injection, use safe DOM APIs such as `textContent` for plain text, and consider Content Security Policy as an additional layer. Sanitization is needed when accepting intentionally permitted HTML.

### 23. What is CSRF?

Cross-Site Request Forgery tricks a browser into sending an unwanted authenticated request to a site. Defenses can include CSRF tokens, appropriate `SameSite` cookie settings, and origin checks. The right setup depends on authentication and deployment architecture.

## JavaScript and frontend

### 24. What is a Promise?

A Promise represents the eventual completion or failure of an asynchronous operation. It can be handled with `.then()`/`.catch()` or `async`/`await`. The browser `fetch` API returns a Promise.

### 25. What does `async`/`await` do?

An `async` function returns a Promise. `await` pauses that function until a Promise settles, allowing asynchronous code to be written in a readable sequence. Errors can be handled with `try`/`catch`.

### 26. Does `fetch` reject when the server returns a 404 or 500?

No. `fetch` generally resolves for HTTP error statuses and rejects for network-level failures. Client code should inspect `response.ok` or `response.status`; this project checks `response.ok` and reads the JSON error message.

### 27. What is the difference between client-side and server-side rendering?

Client-side rendering builds or updates the interface in the browser using JavaScript. Server-side rendering generates HTML on the server and sends it to the browser. This project serves the initial HTML from Flask and uses JavaScript to update the people table after API calls.

## Testing and deployment

### 28. What is the difference between unit, integration, and end-to-end testing?

Unit tests check a small unit in isolation. Integration tests check that components work together, such as a Flask route and a test database. End-to-end tests exercise user-visible flows through a browser or API boundary. A reliable suite often uses all three at appropriate scope.

### 29. How do you test a Flask route without starting a web server?

Use Flask's test client to make in-process HTTP requests to the application. It exercises routing and response handling without binding a network port. Database-dependent routes can be tested using mocks or an isolated test database.

### 30. How should secrets and environment-specific settings be managed?

Load settings from environment variables or a secret manager, keep development `.env` files out of version control, and do not log secret values. Use separate configuration for local, test, staging, and production environments, with least-privilege credentials.

### 31. What is a database migration?

A migration is a versioned, repeatable change to a database schema. Migrations let teams evolve schemas consistently across environments, review changes, and coordinate application releases. For a small learning project, a SQL setup file is simple; larger maintained applications usually use a migration tool.

### 32. How would you make a list endpoint scale?

Add pagination with a stable ordering, support server-side filtering and sorting, select only needed columns, and add indexes that match measured query patterns. Avoid returning an unbounded table. Also consider response size, caching where appropriate, and query monitoring.