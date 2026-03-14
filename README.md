# Library Management API

A sample REST API for a Library Management system built with **FastAPI**, **PostgreSQL**, **Docker**, and **Helm**.

## Features
- Full CRUD API capabilities (Create, Read, Update, Delete) for Books.
- Integrated `borrow` and `return` functionality allowing for dynamic stock management.
- Externalized database connections via environment variables supporting simple transitions from local testing to containerized environments.
- Automatically generates Swagger documentation at `/docs`.

## Tech Stack
- **Framework**: FastAPI
- **Database**: PostgreSQL (via SQLAlchemy)
- **Containerization**: Docker
- **Orchestration / Deployment**: Kubernetes & Helm
- **Data Validation**: Pydantic

## Local Development (Without Docker)

1. Ensure you have Python 3.11+ installed.
2. Initialize your database. A local PostgreSQL database named `library` should be running.
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Set the `DATABASE_URL` environment variable:
   ```bash
   export DATABASE_URL="postgresql://<user>:<password>@localhost:5432/library"
   ```
5. Run the server using Uvicorn:
   ```bash
   uvicorn main:app --reload
   ```
6. Access the API documentation at `http://localhost:8000/docs`.

## Docker Usage

The application is fully containerized and pushed to Docker Hub as `ssaha7714/sample-step-by-step`. 

To run it locally via Docker alongside a test database:
1. Spin up a Postgres Container:
   ```bash
   docker run --name local-postgres -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=library -p 5432:5432 -d postgres
   ```
2. Run the API Container:
   ```bash
   docker run -d -p 8000:8000 --name library-api -e DATABASE_URL=postgresql://postgres:postgres@host.docker.internal:5432/library ssaha7714/sample-step-by-step:latest
   ```

## Kubernetes Deployment (Helm)

This project contains a Helm chart situated in the `library-chart/` directory.

To deploy it to your Kubernetes cluster:
```bash
helm install my-library-app ./library-chart \
  --set postgres.password="your-secure-password"
```
The Helm chart auto-generates your `ConfigMap` and uses `Secret` templates to securely inject database credentials into the pods.
