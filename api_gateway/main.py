
import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import httpx

app = FastAPI(title="API Gateway")

allowed_origins = [
    origin.strip()
    for origin in os.getenv(
        "FRONTEND_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    ).split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_methods=["GET"],
    allow_headers=["*"],
)

EMPLOYEE_URL = "http://127.0.0.1:8002"
DEPARTMENT_URL = "http://127.0.0.1:8001"


@app.get("/")
def home():
    return {"message": "API Gateway is running"}


# Common function to communicate with microservices
async def fetch_data(url):

    try:
        async with httpx.AsyncClient() as client:

            response = await client.get(url, timeout=10.0)

            response.raise_for_status()

            return response.json()

    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=e.response.status_code,
            detail=e.response.json().get(
                "detail", "Microservice error"
            )
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="Microservice is unavailable"
        )


# Get all employees
@app.get("/employees")
async def get_employees():

    return await fetch_data(
        f"{EMPLOYEE_URL}/employees"
    )


# Get employee by ID
@app.get("/employees/{employee_id}")
async def get_employee(employee_id: int):

    return await fetch_data(
        f"{EMPLOYEE_URL}/employees/{employee_id}"
    )


# Get all departments
@app.get("/departments")
async def get_departments():

    return await fetch_data(
        f"{DEPARTMENT_URL}/departments"
    )


# Get department by ID
@app.get("/departments/{department_id}")
async def get_department(department_id: int):

    return await fetch_data(
        f"{DEPARTMENT_URL}/departments/{department_id}"
    )
