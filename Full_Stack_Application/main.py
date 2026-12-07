import logging
import os
from contextlib import asynccontextmanager
from decimal import Decimal
from typing import Annotated

import mysql.connector
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Path, Request, Response, status
from fastapi.responses import FileResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from mysql.connector import Error, IntegrityError
from pydantic import BaseModel, ConfigDict, EmailStr, Field

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
logger = logging.getLogger(__name__)


class ValidatedHTTPBasic(HTTPBasic):
    async def __call__(self, request: Request) -> HTTPBasicCredentials:
        try:
            credentials = await super().__call__(request)
        except HTTPException:
            credentials = None
        if credentials is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials",
                headers={"WWW-Authenticate": "Basic"},
            )
        return credentials


security = ValidatedHTTPBasic(auto_error=False)


def get_db():
    connection = None
    try:
        connection = mysql.connector.connect(
            host=os.getenv("DB_HOST", "127.0.0.1"),
            port=int(os.getenv("DB_PORT", "3306")),
            user=os.environ["DB_USER"],
            password=os.environ["DB_PASSWORD"],
            database=os.environ["DB_NAME"],
            connection_timeout=5,
        )
        yield connection
    except IntegrityError:
        if connection is not None:
            connection.rollback()
        raise HTTPException(status_code=409, detail="Employee ID or email already exists") from None
    except Error:
        if connection is not None:
            connection.rollback()
        logger.exception("Database operation failed")
        raise HTTPException(status_code=503, detail="Database unavailable") from None
    finally:
        if connection is not None:
            connection.close()


Database = Annotated[mysql.connector.MySQLConnection, Depends(get_db)]


def authenticate(
    credentials: Annotated[HTTPBasicCredentials, Depends(security)],
    db: Database,
):
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid credentials",
        headers={"WWW-Authenticate": "Basic"},
    )
    with db.cursor(dictionary=True) as cursor:
        cursor.execute(
            "SELECT id, username FROM users "
            "WHERE BINARY username = %s AND BINARY password = %s LIMIT 1",
            (credentials.username, credentials.password),
        )
        user = cursor.fetchone()
    if user is None:
        raise unauthorized
    return user


@asynccontextmanager
async def lifespan(app: FastAPI):
    database = get_db()
    db = next(database)
    try:
        with db.cursor() as cursor:
            cursor.execute(
                "CREATE TABLE IF NOT EXISTS users ("
                "id INT AUTO_INCREMENT PRIMARY KEY, "
                "username VARCHAR(100) NOT NULL UNIQUE, "
                "password VARCHAR(255) NOT NULL)"
            )
            cursor.execute(
                "CREATE TABLE IF NOT EXISTS employees ("
                "id INT AUTO_INCREMENT PRIMARY KEY, "
                "name VARCHAR(100) NOT NULL, "
                "email VARCHAR(255) NOT NULL UNIQUE, "
                "department VARCHAR(100) NOT NULL, "
                "salary DECIMAL(12, 2) NOT NULL)"
            )
        db.commit()
    finally:
        database.close()
    yield


app = FastAPI(
    title="Employee CRUD API",
    lifespan=lifespan,
)


@app.get("/", include_in_schema=False)
def dashboard():
    return FileResponse(os.path.join(os.path.dirname(__file__), "static", "index.html"))


class EmployeeInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    name: str = Field(min_length=1, max_length=100)
    email: EmailStr = Field(max_length=255)
    department: str = Field(min_length=1, max_length=100)
    salary: Decimal = Field(ge=0, max_digits=12, decimal_places=2)


class Employee(EmployeeInput):
    id: int


class EmployeeCreate(EmployeeInput):
    id: int = Field(gt=0, le=2147483647, strict=True)


EmployeeId = Annotated[int, Path(gt=0)]


def find_employee(employee_id: int, db):
    with db.cursor(dictionary=True) as cursor:
        cursor.execute("SELECT * FROM employees WHERE id = %s", (employee_id,))
        employee = cursor.fetchone()
    if employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")
    return employee


@app.post("/employees", response_model=Employee, status_code=201, dependencies=[Depends(authenticate)])
def create_employee(employee: EmployeeCreate, db: Database):
    with db.cursor() as cursor:
        cursor.execute(
            "INSERT INTO employees (id, name, email, department, salary) "
            "VALUES (%s, %s, %s, %s, %s)",
            (
                employee.id,
                employee.name,
                str(employee.email),
                employee.department,
                employee.salary,
            ),
        )
    db.commit()
    return employee.model_dump()


@app.get("/employees", response_model=list[Employee], dependencies=[Depends(authenticate)])
def list_employees(
    db: Database,
    offset: Annotated[int, Field(ge=0)] = 0,
    limit: Annotated[int, Field(ge=1, le=100)] = 100,
):
    with db.cursor(dictionary=True) as cursor:
        cursor.execute(
            "SELECT * FROM employees ORDER BY id LIMIT %s OFFSET %s",
            (limit, offset),
        )
        return cursor.fetchall()


@app.get("/employees/{employee_id}", response_model=Employee, dependencies=[Depends(authenticate)])
def get_employee(employee_id: EmployeeId, db: Database):
    return find_employee(employee_id, db)


@app.put("/employees/{employee_id}", response_model=Employee, dependencies=[Depends(authenticate)])
def update_employee(employee_id: EmployeeId, employee: EmployeeInput, db: Database):
    find_employee(employee_id, db)
    with db.cursor() as cursor:
        cursor.execute(
            "UPDATE employees SET name = %s, email = %s, department = %s, salary = %s "
            "WHERE id = %s",
            (
                employee.name,
                str(employee.email),
                employee.department,
                employee.salary,
                employee_id,
            ),
        )
    db.commit()
    return {"id": employee_id, **employee.model_dump()}


@app.delete("/employees/{employee_id}", status_code=204, dependencies=[Depends(authenticate)])
def delete_employee(employee_id: EmployeeId, db: Database):
    with db.cursor() as cursor:
        cursor.execute("DELETE FROM employees WHERE id = %s", (employee_id,))
        deleted = cursor.rowcount
    if not deleted:
        raise HTTPException(status_code=404, detail="Employee not found")
    db.commit()
    return Response(status_code=204)