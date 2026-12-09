# People & Teams frontend

The React app reads employees and departments from the API gateway (`/employees` and `/departments`). Selecting a person loads their gateway-backed details from `/employees/{id}`.

## Run locally

Start the department service on port `8001`, the employee service on port `8002`, and the API gateway on port `8000`. Then run:

```sh
cd frontend
npm install
npm run dev
```

By default, the frontend calls `http://localhost:8000`. Set `VITE_API_BASE_URL` in a frontend `.env` file to point at a different gateway URL.
