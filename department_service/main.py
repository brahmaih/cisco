
from fastapi import FastAPI, HTTPException

app = FastAPI()

departments = [
    {"id": 101, "name": "IT"},
    {"id": 102, "name": "HR"},
    {"id": 103, "name": "Finance"}
]


# Get all departments
@app.get("/departments")
def get_departments():
    return departments


# Get department by ID
@app.get("/departments/{department_id}")
def get_department(department_id: int):

    for department in departments:
        if department["id"] == department_id:
            return department

    raise HTTPException(
        status_code=404,
        detail="Department not found"
    )
