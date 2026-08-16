# NexusEnroll — Module Interfaces
**This document is the source of truth for all API contracts.**
Everyone must agree on and lock this before writing any module code.
If an endpoint needs to change, update this document first and notify the team.

Base URL: `http://localhost:8000`

---

## Shared conventions

### HTTP status codes used
- 200: success
- 201: created
- 400: bad request (validation failed, invalid input)
- 401: unauthorized (not logged in)
- 403: forbidden (logged in but wrong role)
- 404: not found
- 409: conflict (e.g. already enrolled, duplicate account)
- 500: server error

### Auth
For simplicity, all protected endpoints expect a header:
```
X-User-ID: <user_id>
X-User-Role: student | faculty | admin
```
No JWT required for this proof-of-concept. The router checks the role header and rejects mismatches with 403.

### Date format
All dates: `YYYY-MM-DD`
All timestamps: `YYYY-MM-DDTHH:MM:SS`

---

## User Module

### POST /users
Create a new user account.

Request:
```json
{
  "name": "string",
  "email": "string",
  "role": "student | faculty | admin",
  "program_id": "int | null"
}
```
Note: `program_id` is required when role is student, null otherwise.

Response 201:
```json
{
  "id": "int",
  "name": "string",
  "email": "string",
  "role": "string",
  "program_id": "int | null"
}
```

Response 409:
```json
{
  "error": "Email already in use."
}
```

---

### GET /users/{user_id}
Get a user account by ID.

Response 200:
```json
{
  "id": "int",
  "name": "string",
  "email": "string",
  "role": "string",
  "program_id": "int | null",
  "is_active": "bool"
}
```

Response 404:
```json
{
  "error": "User not found."
}
```

---

### PUT /users/{user_id}
Edit a user account. Admin only.

Request:
```json
{
  "name": "string | null",
  "email": "string | null",
  "program_id": "int | null"
}
```
Only include fields you want to update.

Response 200:
```json
{
  "id": "int",
  "name": "string",
  "email": "string",
  "role": "string",
  "program_id": "int | null",
  "is_active": "bool"
}
```

---

### DELETE /users/{user_id}
Deactivate a user account. Admin only. Does not delete, sets is_active to false.

Response 200:
```json
{
  "message": "User deactivated."
}
```

---

### POST /auth/login
Simulate login. Returns user details for the session.

Request:
```json
{
  "email": "string"
}
```

Response 200:
```json
{
  "id": "int",
  "name": "string",
  "email": "string",
  "role": "string"
}
```

Response 404:
```json
{
  "error": "No account found with that email."
}
```

---

### GET /users/{user_id}/progress
Get a student's academic progress. Student or admin only.

Response 200:
```json
{
  "student_id": "int",
  "program_id": "int",
  "program_name": "string",
  "completed_courses": [
    {
      "course_id": "int",
      "course_name": "string",
      "credits": "int",
      "grade": "string"
    }
  ],
  "remaining_courses": [
    {
      "course_id": "int",
      "course_name": "string",
      "credits": "int"
    }
  ],
  "total_credits_completed": "int",
  "total_credits_required": "int"
}
```

---

## Course Module

### GET /courses
Browse and search the course catalogue.

Query params (all optional):
- `department`: string
- `course_number`: string
- `keyword`: string (searches name and description)
- `instructor_id`: int

Response 200:
```json
{
  "courses": [
    {
      "id": "int",
      "name": "string",
      "course_number": "string",
      "department": "string",
      "description": "string",
      "credits": "int",
      "prerequisites": [
        {
          "course_id": "int",
          "course_name": "string"
        }
      ]
    }
  ]
}
```

---

### GET /courses/{course_id}
Get a single course with all its ClassListings.

Response 200:
```json
{
  "id": "int",
  "name": "string",
  "course_number": "string",
  "department": "string",
  "description": "string",
  "credits": "int",
  "prerequisites": [
    {
      "course_id": "int",
      "course_name": "string"
    }
  ],
  "class_listings": [
    {
      "id": "int",
      "instructor_name": "string",
      "semester": "string",
      "schedule": "string",
      "room": "string",
      "capacity": "int",
      "enrolled_count": "int",
      "seats_available": "int"
    }
  ]
}
```

---

### POST /courses
Create a course. Admin only.

Request:
```json
{
  "name": "string",
  "course_number": "string",
  "department": "string",
  "description": "string",
  "credits": "int",
  "prerequisite_ids": ["int"]
}
```

Response 201:
```json
{
  "id": "int",
  "name": "string",
  "course_number": "string",
  "department": "string",
  "description": "string",
  "credits": "int",
  "prerequisites": []
}
```

---

### PUT /courses/{course_id}
Edit a course. Admin only.

Request:
```json
{
  "name": "string | null",
  "description": "string | null",
  "credits": "int | null",
  "prerequisite_ids": ["int"] 
}
```

Response 200: same shape as POST /courses response.

---

### DELETE /courses/{course_id}
Delete a course. Admin only.

Response 200:
```json
{
  "message": "Course deleted."
}
```

---

### POST /class-listings
Create a ClassListing for a course. Admin only.

Request:
```json
{
  "course_id": "int",
  "instructor_id": "int",
  "semester": "string",
  "schedule": "string",
  "room": "string",
  "capacity": "int"
}
```

Response 201:
```json
{
  "id": "int",
  "course_id": "int",
  "instructor_id": "int",
  "semester": "string",
  "schedule": "string",
  "room": "string",
  "capacity": "int",
  "enrolled_count": 0,
  "seats_available": "int"
}
```

---

### PUT /class-listings/{listing_id}
Edit a ClassListing. Admin only.

Request:
```json
{
  "schedule": "string | null",
  "room": "string | null",
  "capacity": "int | null"
}
```

Response 200: same shape as POST /class-listings response.

---

### DELETE /class-listings/{listing_id}
Delete a ClassListing. Admin only.

Response 200:
```json
{
  "message": "ClassListing deleted."
}
```

---

### GET /programs
List all degree programs.

Response 200:
```json
{
  "programs": [
    {
      "id": "int",
      "name": "string",
      "total_credits": "int",
      "required_courses": [
        {
          "course_id": "int",
          "course_name": "string",
          "credits": "int"
        }
      ]
    }
  ]
}
```

---

### POST /programs
Create a degree program. Admin only.

Request:
```json
{
  "name": "string",
  "total_credits": "int",
  "required_course_ids": ["int"]
}
```

Response 201:
```json
{
  "id": "int",
  "name": "string",
  "total_credits": "int",
  "required_courses": []
}
```

---

### PUT /programs/{program_id}
Edit a degree program. Admin only.

Request:
```json
{
  "name": "string | null",
  "total_credits": "int | null",
  "required_course_ids": ["int"]
}
```

Response 200: same shape as POST /programs response.

---

### POST /course-change-requests
Faculty submits a request to change a course or ClassListing detail.

Request:
```json
{
  "faculty_id": "int",
  "class_listing_id": "int",
  "change_type": "description | prerequisites | capacity",
  "details": "string"
}
```

Response 201:
```json
{
  "id": "int",
  "faculty_id": "int",
  "class_listing_id": "int",
  "change_type": "string",
  "details": "string",
  "status": "Pending",
  "created_at": "timestamp"
}
```

---

### PUT /course-change-requests/{request_id}/approve
Admin approves a course change request. Admin only.

Response 200:
```json
{
  "id": "int",
  "status": "Approved",
  "approved_at": "timestamp"
}
```

---

### GET /reports/enrolment
Enrolment statistics by department and semester. Admin only.

Query params (all optional):
- `department`: string
- `semester`: string

Response 200:
```json
{
  "report": [
    {
      "department": "string",
      "semester": "string",
      "total_class_listings": "int",
      "total_enrolments": "int",
      "average_fill_rate": "float"
    }
  ]
}
```

---

### GET /reports/workload
Faculty workload report. Admin only.

Query params (optional):
- `semester`: string

Response 200:
```json
{
  "report": [
    {
      "faculty_id": "int",
      "faculty_name": "string",
      "class_listings_count": "int",
      "total_students": "int",
      "semester": "string"
    }
  ]
}
```

---

### GET /reports/popularity
Course popularity trends. Admin only.

Response 200:
```json
{
  "report": [
    {
      "course_id": "int",
      "course_name": "string",
      "total_enrolments_all_time": "int",
      "average_fill_rate": "float"
    }
  ]
}
```

---

### GET /reports/capacity
ClassListings over a given capacity threshold. Admin only.

Query params:
- `threshold`: float (e.g. 0.9 for 90%)
- `department`: string (optional)

Response 200:
```json
{
  "report": [
    {
      "class_listing_id": "int",
      "course_name": "string",
      "department": "string",
      "instructor_name": "string",
      "semester": "string",
      "capacity": "int",
      "enrolled_count": "int",
      "fill_rate": "float"
    }
  ]
}
```

---

## Enrolment Module

### POST /enrolments
Enrol a student into a ClassListing. Runs the full validation strategy chain.

Request:
```json
{
  "student_id": "int",
  "class_listing_id": "int"
}
```

Response 201 (enrolled):
```json
{
  "id": "int",
  "student_id": "int",
  "class_listing_id": "int",
  "status": "enrolled",
  "enrolled_at": "timestamp"
}
```

Response 201 (waitlisted — course is full but prereqs and time conflict passed):
```json
{
  "id": "int",
  "student_id": "int",
  "class_listing_id": "int",
  "status": "waitlisted",
  "waitlist_position": "int",
  "waitlisted_at": "timestamp"
}
```

Response 400 (validation failed):
```json
{
  "error": "string",
  "reason": "missing_prerequisites | time_conflict"
}
```

---

### POST /enrolments/override
Admin force-adds a student into a ClassListing. Bypasses the validation strategy chain entirely.

Request:
```json
{
  "student_id": "int",
  "class_listing_id": "int",
  "admin_id": "int"
}
```

Response 201:
```json
{
  "id": "int",
  "student_id": "int",
  "class_listing_id": "int",
  "status": "enrolled",
  "override": true,
  "enrolled_at": "timestamp"
}
```

---

### DELETE /enrolments/{enrolment_id}
Drop a ClassListing. Triggers notification event for waitlisted students. The full operation is transactional (enrolment removed, capacity updated, schedule updated — all or nothing).

Response 200:
```json
{
  "message": "Enrolment dropped.",
  "enrolment_id": "int",
  "class_listing_id": "int"
}
```

Response 404:
```json
{
  "error": "Enrolment not found."
}
```

---

### GET /enrolments/student/{student_id}
Get all current and past enrolments for a student.

Response 200:
```json
{
  "student_id": "int",
  "enrolments": [
    {
      "enrolment_id": "int",
      "class_listing_id": "int",
      "course_name": "string",
      "instructor_name": "string",
      "semester": "string",
      "schedule": "string",
      "room": "string",
      "status": "enrolled | waitlisted | dropped",
      "enrolled_at": "timestamp"
    }
  ]
}
```

---

## Grading Module

### GET /rosters/{class_listing_id}
Get the class roster for a ClassListing. Faculty or admin only.

Response 200:
```json
{
  "class_listing_id": "int",
  "course_name": "string",
  "semester": "string",
  "students": [
    {
      "student_id": "int",
      "name": "string",
      "email": "string",
      "enrolment_id": "int",
      "grade": "string | null",
      "grade_state": "Pending | Submitted | null"
    }
  ]
}
```

---

### POST /grades
Submit a grade for a student. Faculty only. Grade starts in Pending state.

Request:
```json
{
  "enrolment_id": "int",
  "value": "string"
}
```

Valid values: A+, A, A-, B+, B, B-, C+, C, C-, D, F

Response 201:
```json
{
  "id": "int",
  "enrolment_id": "int",
  "value": "string",
  "state": "Pending",
  "submitted_at": "timestamp"
}
```

Response 400 (invalid grade value):
```json
{
  "error": "Invalid grade value.",
  "valid_values": ["A+", "A", "A-", "B+", "B", "B-", "C+", "C", "C-", "D", "F"]
}
```

---

### POST /grades/batch
Submit grades for multiple students in one ClassListing. Faculty only. If one grade is invalid, that entry is skipped and reported in the errors list. All valid grades are still saved.

Request:
```json
{
  "class_listing_id": "int",
  "grades": [
    {
      "enrolment_id": "int",
      "value": "string"
    }
  ]
}
```

Response 200:
```json
{
  "saved": [
    {
      "enrolment_id": "int",
      "value": "string",
      "state": "Pending"
    }
  ],
  "errors": [
    {
      "enrolment_id": "int",
      "value": "string",
      "reason": "string"
    }
  ]
}
```

---

### PUT /grades/{grade_id}/approve
Admin approves a grade, moving it from Pending to Submitted.

Response 200:
```json
{
  "id": "int",
  "enrolment_id": "int",
  "value": "string",
  "state": "Submitted",
  "approved_at": "timestamp"
}
```

Response 400 (already submitted):
```json
{
  "error": "Grade is already submitted."
}
```

---

## Notification Module

The notification module has no public-facing endpoints. It subscribes to the internal event bus and sends alerts in response to events published by other modules.

### Events it listens for

| Event | Published by | Action |
|---|---|---|
| enrolment.dropped | enrolment module | Alert next student on the waitlist that a spot is available |
| enrolment.confirmed | enrolment module | Alert advisor if student enrolled in a course relevant to their program |
| grade.submitted | grading module | No external alert, internal log only |
| system.error | any module | Alert admin accounts |

### GET /notifications/{user_id}
Get a list of notifications for a user.

Response 200:
```json
{
  "user_id": "int",
  "notifications": [
    {
      "id": "int",
      "message": "string",
      "created_at": "timestamp",
      "read": "bool"
    }
  ]
}
```

---

## Facade Endpoints

The student, faculty, and admin facades are thin wrappers. They do not have their own data — they call the domain module endpoints internally. Their routes are prefixed for clarity.

### Student facade

| Method | Path | Calls |
|---|---|---|
| GET | /student/courses | GET /courses |
| GET | /student/courses/{course_id} | GET /courses/{course_id} |
| POST | /student/enrolments | POST /enrolments |
| DELETE | /student/enrolments/{id} | DELETE /enrolments/{id} |
| GET | /student/schedule | GET /enrolments/student/{user_id} |
| GET | /student/progress | GET /users/{user_id}/progress |
| GET | /student/notifications | GET /notifications/{user_id} |

### Faculty facade

| Method | Path | Calls |
|---|---|---|
| GET | /faculty/roster/{class_listing_id} | GET /rosters/{class_listing_id} |
| POST | /faculty/grades | POST /grades |
| POST | /faculty/grades/batch | POST /grades/batch |
| POST | /faculty/change-requests | POST /course-change-requests |
| GET | /faculty/notifications | GET /notifications/{user_id} |

### Admin facade

| Method | Path | Calls |
|---|---|---|
| POST | /admin/users | POST /users |
| PUT | /admin/users/{id} | PUT /users/{id} |
| DELETE | /admin/users/{id} | DELETE /users/{id} |
| POST | /admin/courses | POST /courses |
| PUT | /admin/courses/{id} | PUT /courses/{id} |
| DELETE | /admin/courses/{id} | DELETE /courses/{id} |
| POST | /admin/class-listings | POST /class-listings |
| PUT | /admin/class-listings/{id} | PUT /class-listings/{id} |
| DELETE | /admin/class-listings/{id} | DELETE /class-listings/{id} |
| POST | /admin/programs | POST /programs |
| PUT | /admin/programs/{id} | PUT /programs/{id} |
| POST | /admin/enrolments/override | POST /enrolments/override |
| PUT | /admin/grades/{id}/approve | PUT /grades/{id}/approve |
| PUT | /admin/change-requests/{id}/approve | PUT /course-change-requests/{id}/approve |
| GET | /admin/reports/enrolment | GET /reports/enrolment |
| GET | /admin/reports/workload | GET /reports/workload |
| GET | /admin/reports/popularity | GET /reports/popularity |
| GET | /admin/reports/capacity | GET /reports/capacity |
| GET | /admin/notifications | GET /notifications/{user_id} |
