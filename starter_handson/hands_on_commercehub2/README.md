# CommerceHub Order Management API

A small FastAPI application demonstrating layered responsibilities, the Single
Responsibility Principle, dependency inversion, a repository contract, and
FastAPI dependency injection.

## Run

```bash
python3 -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs to try the API. Create an order with the sample
below; `GET /orders` will return it until the server restarts.

```json
{
  "customer_name": "Anu",
  "items": [
    {"name": "Notebook", "quantity": 2, "unit_price": 50},
    {"name": "Pen", "quantity": 1, "unit_price": 20}
  ]
}
```

Run the service tests from the project root:

```bash
python3 -m pytest -q
```

## Design

- `app/main.py` owns HTTP routes and obtains an `OrderService` through `Depends`.
- `app/service.py` owns order workflows and the `calculate_total()` business rule.
- `app/repository.py` defines the `OrderRepository` Protocol and its in-memory
  implementation. The API shares one repository for the lifetime of the process.
- `app/models.py` defines validated request and response data.

The service depends on the repository contract rather than constructing a
storage implementation. That keeps business rules independently testable and
allows storage to be replaced without changing the route or service workflow.