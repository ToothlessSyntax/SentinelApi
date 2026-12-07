
# SentinelAPI

**Automated API Security Testing & Fuzzing Framework**

SentinelAPI is a Python-based API security testing framework designed to analyze API specifications, generate test cases, and identify potential security weaknesses in controlled testing environments.

The project focuses on schema-aware API testing and multi-user authorization testing, particularly Broken Object Level Authorization (BOLA).

**Development status:** Early development. OpenAPI parser implemented; test-case generation is the next milestone.

## Project Objectives

- Parse OpenAPI specifications and discover API endpoints.
- Extract HTTP methods, parameters, request-body fields, and response definitions.
- Generate valid, invalid, and boundary-value test inputs.
- Automate API security checks.
- Identify potential authentication and authorization weaknesses.
- Produce reproducible findings with evidence and remediation guidance.

## Architecture

```text
OpenAPI Specification
        |
        v
   OpenAPI Parser
        |
        v
 Test Case Generator
        |
        v
  HTTP Request Engine
        |
        v
 Security Analyzer
        |
        v
 Vulnerability Reports
```

## Current Implementation

### OpenAPI Parser

- Endpoint discovery.
- HTTP method extraction.
- Path and header parameter extraction.
- JSON request-body field extraction.
- Response status-code extraction.
- Nullable parameter type handling through `anyOf`.
- Local `$ref` resolution.
- JSON Pointer escaped-reference handling.

### Controlled API Security Lab

A local FastAPI application provides:

- Authentication using test bearer tokens.
- Vulnerable account endpoint demonstrating BOLA.
- Secure account endpoint enforcing ownership checks.
- Account creation endpoint for request-body validation experiments.

The lab uses fictional users and account data.

## Technology Stack

- Python
- FastAPI
- HTTPX
- Uvicorn
- Pytest
- OpenAPI

## Project Structure

```text
sentinel-api/
|-- lab/
|   |-- __init__.py
|   |-- main.py
|-- scanner/
|   |-- __init__.py
|   |-- openapi_parser.py
|-- tests/
|   |-- test_openapi_parser.py
|-- docs/
|-- reports/
|-- requirements.txt
|-- README.md
|-- .gitignore
```

## Setup

Clone the repository:

```bash
git clone <repository-url>
cd sentinel-api
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it in Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run the Local Security Lab

Start the API server:

```bash
uvicorn lab.main:app --host 127.0.0.1 --port 8000 --reload
```

OpenAPI specification:

http://127.0.0.1:8000/openapi.json

Interactive API documentation:

http://127.0.0.1:8000/docs

Keep the server running while executing integration tests.

## Run Tests

From the project root:

```bash
python -m pytest -v
```

**Current test status:** 8 tests passing.

## Security and Responsible Use

SentinelAPI is being developed for authorized security testing and controlled local environments.

The included vulnerable endpoints are intentionally insecure for educational and testing purposes. Do not expose the lab to public networks or use the framework against systems without explicit authorization.

## Development Roadmap

- [x] Initial FastAPI security lab
- [x] OpenAPI parser
- [x] Initial automated parser tests
- [ ] Schema-aware test-case generator
- [ ] HTTP request engine
- [ ] Authentication testing
- [ ] BOLA detection
- [ ] Input validation and mass-assignment testing
- [ ] Response analysis
- [ ] Vulnerability reporting
- [ ] Evaluation and benchmarking

## Author

Developed as an independent security engineering project.
