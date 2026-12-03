
from fastapi import FastAPI, HTTPException
import httpx

app = FastAPI()

employees = [
    {"id": 1, "name": "Ravi", "department_id": 101},
    {"id": 2, "name": "Rahul", "department_id": 102},
    {"id": 3, "name": "Priya", "department_id": 103}
]

DEPARTMENT_URL = "http://127.0.0.1:8001/departments"


# Get all employees
@app.get("/employees")
def get_employees():
    return employees


# Get employee with department details
@app.get("/employees/{employee_id}")
async def get_employee(employee_id: int):

    for employee in employees:

        if employee["id"] == employee_id:

            department_id = employee["department_id"]

            # Connect to Department Microservice
            try:
                async with httpx.AsyncClient() as client:

                    response = await client.get(
                        f"{DEPARTMENT_URL}/{department_id}",
                        timeout=5.0
                    )

                    response.raise_for_status()
                    department = response.json()

            except httpx.HTTPError:
                raise HTTPException(
                    status_code=503,
                    detail="Unable to fetch department details"
                )

            return {
                "employee_id": employee["id"],
                "employee_name": employee["name"],
                "department": department
            }

    raise HTTPException(
        status_code=404,
        detail="Employee not found"
    )
