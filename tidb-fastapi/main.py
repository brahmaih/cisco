
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from database import get_connection

app = FastAPI(title="Employee Management System")
app.mount("/static", StaticFiles(directory="static"), name="static")


class EmployeeCreate(BaseModel):
    name: str
    age: int
    salary: float
    desig: str


class EmployeeUpdate(BaseModel):
    name: str
    age: int
    salary: float
    desig: str


@app.get("/")
def home():
    return {"message": "Employee Management System"}


@app.get("/app", include_in_schema=False)
def employee_app():
    return FileResponse("static/index.html")


@app.get("/employees")
def get_all_employees():
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM employee ORDER BY id")
            return cursor.fetchall()
    finally:
        connection.close()


@app.get("/employees/{employee_id}")
def get_employee(employee_id: int):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM employee WHERE id = %s", (employee_id,))
            employee = cursor.fetchone()

        if employee is None:
            raise HTTPException(status_code=404, detail="Employee not found")

        return employee
    finally:
        connection.close()


@app.post("/employees", status_code=201)
def create_employee(employee: EmployeeCreate):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT COALESCE(MAX(id), 0) + 1 AS next_id FROM employee FOR UPDATE")
            employee_id = cursor.fetchone()["next_id"]
            cursor.execute(
                "INSERT INTO employee (id, name, age, salary, desig) VALUES (%s, %s, %s, %s, %s)",
                (employee_id, employee.name, employee.age, employee.salary, employee.desig),
            )
        connection.commit()

        return {
            "id": employee_id,
            "name": employee.name,
            "age": employee.age,
            "salary": employee.salary,
            "desig": employee.desig,
        }
    finally:
        connection.close()


@app.put("/employees/{employee_id}")
def update_employee(employee_id: int, employee: EmployeeUpdate):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT id FROM employee WHERE id = %s", (employee_id,))
            if cursor.fetchone() is None:
                raise HTTPException(status_code=404, detail="Employee not found")

            cursor.execute(
                "UPDATE employee SET name=%s, age=%s, salary=%s, desig=%s WHERE id=%s",
                (employee.name, employee.age, employee.salary, employee.desig, employee_id),
            )
        connection.commit()

        return {
            "id": employee_id,
            "name": employee.name,
            "age": employee.age,
            "salary": employee.salary,
            "desig": employee.desig,
        }
    finally:
        connection.close()


@app.delete("/employees/{employee_id}", status_code=204)
def delete_employee(employee_id: int):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("DELETE FROM employee WHERE id = %s", (employee_id,))
            if cursor.rowcount == 0:
                raise HTTPException(status_code=404, detail="Employee not found")
        connection.commit()
    finally:
        connection.close()

    return None
