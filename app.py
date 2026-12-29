import os

import mysql.connector
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request, send_from_directory
from werkzeug.security import generate_password_hash

load_dotenv()

app = Flask(__name__)


def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "crud"),
    )


def close_database(connection, cursor=None):
    if cursor is not None:
        cursor.close()
    if connection is not None and connection.is_connected():
        connection.close()


def read_user_data(require_password=False):
    if not request.is_json:
        return None, (jsonify(error="Send the request body as JSON."), 400)

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return None, (jsonify(error="The JSON body must be an object."), 400)

    fields = ("firstname", "lastName", "emailId")
    if any(not isinstance(data.get(field), str) for field in fields):
        return None, (jsonify(error="First name, last name, and email must be text."), 400)

    values = {field: data[field].strip() for field in fields}
    if any(not values[field] for field in fields):
        return None, (jsonify(error="First name, last name, and email are required."), 400)

    if "@" not in values["emailId"]:
        return None, (jsonify(error="Enter a valid email address."), 400)

    password = data.get("password", "")
    if not isinstance(password, str):
        return None, (jsonify(error="Password must be text."), 400)
    password = password.strip()
    if require_password and not password:
        return None, (jsonify(error="Password is required for a new user."), 400)

    return {**values, "password": password}, None


def database_error(error):
    app.logger.exception("MySQL operation failed: %s", error)
    if getattr(error, "errno", None) == 1062:
        return jsonify(error="That email address is already in use."), 409
    return jsonify(error="The database operation failed. Check the MySQL settings and try again."), 503


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/favicon.ico")
def favicon():
    return send_from_directory(
        app.static_folder,
        "favicon.svg",
        mimetype="image/svg+xml",
    )


@app.get("/api/users")
def list_users():
    connection = cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, firstname, lastName, emailId FROM users ORDER BY id DESC"
        )
        return jsonify(users=cursor.fetchall())
    except mysql.connector.Error as error:
        return database_error(error)
    finally:
        close_database(connection, cursor)


@app.get("/api/users/<int:user_id>")
def get_user(user_id):
    connection = cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, firstname, lastName, emailId FROM users WHERE id = %s",
            (user_id,),
        )
        user = cursor.fetchone()
        if user is None:
            return jsonify(error="User not found."), 404
        return jsonify(user=user)
    except mysql.connector.Error as error:
        return database_error(error)
    finally:
        close_database(connection, cursor)


@app.post("/api/users")
def create_user():
    data, error_response = read_user_data(require_password=True)
    if error_response:
        return error_response

    connection = cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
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
        return jsonify(message="User created.", id=cursor.lastrowid), 201
    except mysql.connector.Error as error:
        return database_error(error)
    finally:
        close_database(connection, cursor)


@app.put("/api/users/<int:user_id>")
def update_user(user_id):
    data, error_response = read_user_data()
    if error_response:
        return error_response

    connection = cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("SELECT id FROM users WHERE id = %s", (user_id,))
        if cursor.fetchone() is None:
            return jsonify(error="User not found."), 404

        if data["password"]:
            cursor.execute(
                "UPDATE users SET firstname = %s, lastName = %s, emailId = %s, "
                "`password` = %s WHERE id = %s",
                (
                    data["firstname"],
                    data["lastName"],
                    data["emailId"],
                    generate_password_hash(data["password"]),
                    user_id,
                ),
            )
        else:
            cursor.execute(
                "UPDATE users SET firstname = %s, lastName = %s, emailId = %s "
                "WHERE id = %s",
                (data["firstname"], data["lastName"], data["emailId"], user_id),
            )
        connection.commit()
        return jsonify(message="User updated.")
    except mysql.connector.Error as error:
        return database_error(error)
    finally:
        close_database(connection, cursor)


@app.delete("/api/users/<int:user_id>")
def delete_user(user_id):
    connection = cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
        if cursor.rowcount == 0:
            return jsonify(error="User not found."), 404
        connection.commit()
        return jsonify(message="User deleted.")
    except mysql.connector.Error as error:
        return database_error(error)
    finally:
        close_database(connection, cursor)


@app.errorhandler(404)
def page_not_found(_error):
    if request.path == "/api" or request.path.startswith("/api/"):
        return jsonify(error="API endpoint not found."), 404
    return "Page not found.", 404


@app.errorhandler(405)
def method_not_allowed(_error):
    if request.path == "/api" or request.path.startswith("/api/"):
        return jsonify(error="Method not allowed for this API endpoint."), 405
    return "Method not allowed.", 405


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("APP_PORT", "5000")), debug=False)
