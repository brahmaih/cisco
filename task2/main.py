from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pathlib import Path
from database import get_connection

app = FastAPI()
FRONTEND = Path(__file__).parent / "static" / "index.html"


@app.get("/")
def home():
    return FileResponse(FRONTEND)


@app.get("/employees")
def get_all_employees():
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM employee")
            return cursor.fetchall()

    finally:
        connection.close()


@app.get("/employees/{id}")
def get_employee(id: int):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM employee WHERE id = %s",
                (id,)
            )

            employee = cursor.fetchone()

        if employee is None:
            raise HTTPException(
                status_code=404,
                detail="Employee not found"
            )

        return employee

    finally:
        connection.close()