# Equipment Rental Management (ERM)

A small Flask REST API for tracking equipment, renters, and rentals. Data is
stored **in memory** (plain Python objects, no database) and is reset every
time the app restarts — this project is meant to run before you've covered
databases.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

The API runs at `http://127.0.0.1:5000`.

## Web UI

Open `http://127.0.0.1:5000/` in a browser for a basic HTML front end (plain
forms and tables, no JavaScript) to add/delete equipment and renters, and
check equipment in/out:

| Page | Path |
|---|---|
| Home | `/` |
| Equipment | `/ui/equipment` |
| Renters | `/ui/renters` |
| Rentals | `/ui/rentals` |

This UI is separate from the JSON API below — it's there so you can see the
app working without a REST client, and calls the same in-memory store.

## Entities

- **Equipment**: `id, name, category, total_units, available_units`
- **Renter**: `id, name, email, membership_date`
- **Rental**: `id, equipment_id, renter_id, rental_date, due_date, return_date`

## JSON API Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/equipment` | List all equipment |
| POST | `/equipment` | Add an equipment item |
| GET | `/equipment/<id>` | Get one equipment item |
| PUT | `/equipment/<id>` | Update an equipment item |
| DELETE | `/equipment/<id>` | Delete an equipment item |
| PATCH | `/equipment/<id>/status` | Mark equipment available or out of service (`is_available`) |
| GET | `/equipment/<id>/availability` | Show available units and service status |
| GET | `/renters` | List all renters |
| POST | `/renters` | Create a renter |
| GET | `/renters/<id>` | Get one renter |
| PUT | `/renters/<id>` | Update a renter |
| DELETE | `/renters/<id>` | Delete a renter |
| POST | `/rentals` | Check out equipment (`equipment_id`, `renter_id`) |
| PUT | `/rentals/<id>/return` | Return rented equipment |
| GET | `/rentals?renter_id=&equipment_id=` | Look up rentals |
| GET | `/rentals/overdue` | List unreturned rentals with a due date before today |
| PUT | `/rentals/<id>/extend` | Extend an active rental (`days`) |
| PUT | `/rentals/<id>/deposit/release` | Release a deposit after the rental is returned |

Checkout rejects unknown renters, out-of-service equipment, and equipment with
no units left. The browser checkout form follows the same availability rules.
The overdue endpoint excludes already returned rentals and rentals due today.

## Tests

Run the existing unit and integration tests:

```bash
python -m pytest tests --ignore=tests/e2e -v
```

## Assignment 4: End-to-End Testing and Docker

### Prerequisites

- Python 3.12
- pip
- Docker Desktop or Docker Engine
- Playwright with Chromium

Run all commands from the `equipment-rental-management` directory.

### Playwright Setup

Activate the virtual environment and install the required dependencies:

```bash
source .venv/bin/activate
pip install -r requirements.txt
python -m playwright install chromium
```

### End-to-End Testing Locally

Start the Flask application in one terminal:

```bash
python run.py
```

In a separate terminal, activate the virtual environment and run:

```bash
source .venv/bin/activate
python -m pytest tests/e2e -v --headed
```

To run Mattox's individual tests:

```bash
python -m pytest tests/e2e/test_a4_mattox.py -v --headed
```

The E2E tests use Playwright to simulate browser interactions, verify successful workflows, and check invalid-input scenarios. Tests are designed to run independently without relying on records created by previous tests.

### Docker Installation

Install Docker Desktop or Docker Engine and verify the installation:

```bash
docker --version
```

### Building the Docker Image

```bash
docker build -t cisc327-a4 .
```

### Running the Docker Container

Stop the local Flask application before starting Docker to avoid a port conflict.

```bash
docker run --rm --name cisc327-a4-container -p 5000:5000 cisc327-a4
```

The application listens on `0.0.0.0` inside the container and exposes port `5000`.

Open the application in a browser:

http://127.0.0.1:5000/

Verify that the container is running and responding to HTTP requests:

```bash
docker ps
curl -I http://127.0.0.1:5000/ui/renters
```

### End-to-End Testing Against Docker

With the Docker container running, open a separate terminal and execute:

```bash
source .venv/bin/activate
python -m pytest tests/e2e -v --headed
```

The same E2E tests are used for both the local Flask application and the Docker container without modifying the test scripts.

### Member A Test Results

| Test Scenario | Local Flask | Docker |
|---|---|---|
| Successful renter registration | Passed | Passed |
| Invalid email rejection | Passed | Passed |

Both Member A tests passed in both environments.

### Stopping the Docker Container

```bash
docker stop cisc327-a4-container
```

Alternatively, press Ctrl+C in the terminal running the container.

### Docker Hub

The Docker image is available at:

https://hub.docker.com/r/moluwa/cisc327-a4

Download the published image:

```bash
docker pull moluwa/cisc327-a4:latest
```

Run the published image:

```bash
docker run --rm -p 5000:5000 moluwa/cisc327-a4:latest
```

### Data Persistence

The application uses in-memory data storage. All equipment, renter, and rental records are lost when the application restarts or the Docker container stops.

No external database, persistent volumes, or Docker Compose configuration is required.
