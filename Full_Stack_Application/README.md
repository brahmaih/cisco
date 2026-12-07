# Employee CRUD API

FastAPI, MySQL, and HTTP Basic Authentication. All application code is in
`main.py`. Each employee request checks the supplied username and plaintext
password directly against the MySQL `users` table. No JWT or password hashing.

Plaintext passwords are for local learning only. HTTP Basic credentials are
Base64-encoded, not encrypted. Use HTTPS outside localhost and do not use real
or reused passwords with this example.

## Setup

Requires Python 3.10+ and a running MySQL 8+ server.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

As a MySQL administrator, create a database and an application database account:

```sql
CREATE DATABASE employee_db CHARACTER SET utf8mb4;
CREATE USER 'employee_app'@'127.0.0.1' IDENTIFIED BY 'change_this_database_password';
GRANT SELECT, INSERT, UPDATE, DELETE, CREATE ON employee_db.*
TO 'employee_app'@'127.0.0.1';
```

Set `.env` to match your MySQL connection. `DB_USER` and `DB_PASSWORD` are the
database connection account, not the HTTP Basic login. The `.env` file is ignored
by Git.

```bash
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Startup creates `users` and `employees` if they do not exist. Using your MySQL
administrator session, insert the dashboard HTTP Basic login after startup:

```sql
USE employee_db;
INSERT INTO users (username, password) VALUES ('admin', 'Admin123');
```

There is deliberately no public registration API or hardcoded authentication
fallback. Username and password comparisons are case-sensitive.

## Usage

Open http://127.0.0.1:8000/ for the employee dashboard and sign in with the user
stored in MySQL (`admin` / `Admin123` for the setup above). The API documentation
at http://127.0.0.1:8000/docs is also available; every employee operation
requires Basic Authentication.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| POST | `/employees` | Create employee with a supplied positive integer ID |
| GET | `/employees?offset=0&limit=100` | List employees |
| GET | `/employees/{id}` | Get employee |
| PUT | `/employees/{id}` | Replace employee details |
| DELETE | `/employees/{id}` | Delete employee |

```bash
curl -u admin:Admin123 -X POST http://127.0.0.1:8000/employees \
  -H 'Content-Type: application/json' \
  -d '{"id":101,"name":"Alex Smith","email":"alex@example.com","department":"Engineering","salary":60000}'

curl -u admin:Admin123 http://127.0.0.1:8000/employees

curl -u admin:wrong_password http://127.0.0.1:8000/employees
```

POST requires a unique positive integer `id` (maximum `2147483647`). PUT takes
the ID from the URL; do not include it in the PUT request body.

Missing or incorrect credentials return HTTP `401`, the `WWW-Authenticate: Basic`
header, and `{"detail":"Invalid credentials"}`. Duplicate employee emails return
`409`, as do duplicate employee IDs. Unknown employee IDs return `404`, invalid input returns `422`, and database
connection failures return `503`.