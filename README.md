# NexusEnroll

A modernised course enrolment system built for Nexus University, developed as part of Assignment 3 for SCS 2303 (Software Architecture) at UCSC.

## About the project

NexusEnroll replaces LegacyEnroll, a monolithic enrolment system that has been in use for over 20 years. The new system supports three types of users: students, faculty, and administrators, and is built to handle high traffic during peak enrolment periods.

The project uses a 3-Tier Architecture:

- Presentation Tier: a single page web application (HTML, CSS, JavaScript)
- Business Logic Tier: a Python FastAPI backend split into modules
- Data Tier: SQLite, accessed only through the business tier

## Backend modules

The backend has two layers of modules. Five domain modules own the core business logic, and three facade modules expose role-based interfaces on top of them.

### Domain modules

- user: accounts, authentication, and roles for students, faculty, and admins. Academic progress tracking.
- course: course catalogue, ClassListings (scheduled class instances students attend), degree programs, prerequisites, capacity management, reporting, and course change requests.
- enrolment: adding and dropping ClassListings, validation rules (prerequisites, capacity, time conflicts), waitlist management, and all-or-nothing transactions.
- grading: grade submission and approval workflow per ClassListing, class rosters.
- notification: automated alerts for waitlist updates, dropped courses, and system errors.

### Facade modules

- student: browse courses and ClassListings, add/drop, view schedule, check academic progress.
- faculty: view class rosters, submit grades, request course changes.
- admin: manage courses, ClassListings, programs, and accounts. Override enrolment rules. Generate reports.

## Key concepts

A **Course** is the academic subject (e.g. CS301 Software Architecture). A **ClassListing** is the specific scheduled instance of that course that students attend (e.g. CS301, Semester 1 2026, Monday/Wednesday 9am, Room 301, Prof. Silva, 30 seats). Students enrol into a ClassListing, not just a Course.

## Design patterns used

- Observer: notification module subscribes to enrolment and grade events via an event bus, sending alerts without being coupled to enrolment or grading logic.
- State: grade approval lifecycle (Pending to Submitted) and course change request approval (Pending to Approved).
- Strategy: enrolment validation rules (prerequisites, capacity, time conflicts) as swappable strategy classes. Admin force-add bypasses the strategy chain entirely.
- Factory Method: creates the correct user subtype (Student, Faculty, Admin) from account data.
- Facade: student, faculty, and admin modules present simplified role-based interfaces over the five domain modules.

## Getting started

### Requirements

- Python 3.10 or later
- pip

### Setup

Clone the repository:

```
git clone https://github.com/<your-username>/nexusenroll.git
cd nexusenroll
```

Create and activate a virtual environment:

```
python -m venv venv
source venv/bin/activate
```

On Windows use:

```
venv\Scripts\activate
```

Install dependencies:

```
pip install -r backend/requirements.txt
```

### Running the backend

```
uvicorn backend.main:app --reload
```

API available at http://localhost:8000. Interactive API docs at http://localhost:8000/docs.

### Running the frontend

Open frontend/index.html directly in a browser, or serve it with a local server:

```
cd frontend
python -m http.server 5500
```

Then visit http://localhost:5500.

### Running the test scenarios

```
python scripts/demo_scenarios.py
```

Walks through all student, faculty, and admin user stories end to end.

## Project structure

```
nexusenroll/
    backend/
        main.py
        shared/
            entities.py
            events.py
            database.py
            exceptions.py
        modules/
            user/
            course/
            enrolment/
            grading/
            notification/
            student/
            faculty/
            admin/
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
| user | Dilshan |
| course | Vihanga |
| enrolment | Widuruwana |
| grading and notification | Minadee |
| frontend and facade modules | Udantha |

## License

This project was built for academic purposes as part of a university assignment.