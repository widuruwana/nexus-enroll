# NexusEnroll

A modernised course enrolment system built for Nexus University, developed as part of Assignment 3 for SCS 2303 (Software Architecture) at UCSC.

## About the project

NexusEnroll replaces LegacyEnroll, a monolithic enrolment system that has been in use for over 20 years. The new system supports three types of users: students, faculty, and administrators, and is built to handle high traffic during peak enrolment periods.

The project uses a 3-Tier Architecture:

- Presentation Tier: a single page web application (HTML, CSS, JavaScript)
- Business Logic Tier: a Python FastAPI backend, split internally into five modules
- Data Tier: SQLite / in-memory storage, accessed only through the business tier

The five backend modules are:

- User: accounts, authentication, roles, academic progress tracking
- Course: catalogue, programs, prerequisites, capacity, reporting, course change requests
- Enrolment: add/drop courses, validation rules, waitlist, transactions
- Grading: grade submission and approval workflow, class rosters
- Notification: automated alerts for waitlist updates, dropped courses, and system errors

## Design patterns used

- Observer: used in the Notification module to alert students and advisors when enrolment events occur, without coupling notification logic to the core enrolment code
- State: used to manage the grade approval lifecycle (Pending to Submitted) and course change request approval
- Strategy: used to encapsulate individual enrolment validation rules (prerequisites, capacity, time conflicts), so new rules can be added without changing existing logic
- Factory Method: used to create user accounts of different types (student, faculty, admin) and report objects

## Getting started

### Requirements

- Python 3.10 or later
- pip

### Setup

Clone the repository:

```
git clone https://github.com/<org-or-username>/nexusenroll.git
cd nexusenroll
```

Create and activate a virtual environment:

```
python -m venv venv
source venv/bin/activate
```

On Windows, use `venv\Scripts\activate` instead.

Install dependencies:

```
pip install -r backend/requirements.txt
```

### Running the backend

```
uvicorn backend.main:app --reload
```

The API will be available at `http://localhost:8000`. Interactive API docs are available at `http://localhost:8000/docs`.

### Running the frontend

Open `frontend/index.html` in a browser, or serve the folder with a simple local server:

```
cd frontend
python -m http.server 5500
```

Then visit `http://localhost:5500`.

### Running the test scenarios

A scripted demo that walks through the main student, faculty, and admin use cases is included:

```
python scripts/demo_scenarios.py
```

## Project structure

```
nexusenroll/
    backend/
        main.py
        requirements.txt
        shared/
        modules/
            user/
            course/
            enrolment/
            grading/
            notification/
    frontend/
        index.html
        css/
        js/
    docs/
        module-interfaces.md
        architecture-diagram.png
        uml/
        report.md
    scripts/
        demo_scenarios.py
```

## Team

Built by a team of five for SCS 2303, Software Architecture, UCSC.

| Module | Owner |
|---|---|
| User | TBD |
| Course | TBD |
| Enrolment | TBD |
| Grading and Notification | TBD |
| Frontend | TBD |

## License

This project was built for academic purposes as part of a university assignment.
