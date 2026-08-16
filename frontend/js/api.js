const BASE = "http://localhost:8000";


async function login(email) {
    const res = await fetch(`${BASE}/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email })
    });
    return res.json();
}

function getAuthHeaders() {
    const user = JSON.parse(sessionStorage.getItem("user") || "{}");
    return {
        "X-User-ID": user.id,
        "X-User-Role": user.role,
        "Content-Type": "application/json"
    };
}


// Student API Calls

async function getCourses(filters = {}) {
    const params = new URLSearchParams(filters).toString();
    const res = await fetch(`${BASE}/student/courses?${params}`, {
        headers: getAuthHeaders()
    });
    return res.json();
}


async function getCourseDetail(courseId) {
    const res = await fetch(`${BASE}/student/courses/${courseId}`, {
        headers: getAuthHeaders()
    });
    return res.json();
}


async function enrolStudent(studentId, classListingId) {
    const res = await fetch(`${BASE}/student/enrolments`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify({ studentId, classListingId })
    });
    return res.json();
}


async function dropClass(enrolmentId) {
    const res = await fetch(`${BASE}/student/enrolments/${enrolmentId}`, {
        method: "DELETE",
        headers: getAuthHeaders()
    });
    return res.json();
}


async function getSchedule() {
    const res = await fetch(`${BASE}/student/schedule`, {
        headers: getAuthHeaders()
    });
    return res.json();
}


async function getAcademicProgress() {
    const res = await fetch(`${BASE}/student/progress`, {
        headers: getAuthHeaders()
    });
    return res.json();
}


async function getStudentNotifications() {
    const res = await fetch(`${BASE}/student/notifications`, {
        headers: getAuthHeaders()
    });
    return res.json();
}


// Faculty API Calls
 
async function getRoster(classListingId) {
    const res = await fetch(`${BASE}/faculty/roster/${classListingId}`, {
        headers: getAuthHeaders()
    });
    return res.json();
}


async function submitGrade(studentId, classListingId, grade) {
    const res = await fetch(`${BASE}/faculty/grades`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify({ studentId, classListingId, grade })
    });
    return res.json();
}


async function submitBatchGrades(classListingId, grades ) {
    const res = await fetch(`${BASE}/faculty/grades/batch`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify({ classListingId, grades })
    });
    return res.json();
}


async function submitChangeRequest(courseId, changes) {
    const res = await fetch(`${BASE}/faculty/change-requests`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify({ courseId, changes })
    });
    return res.json();
}


async function getFacultyNotifications() {
    const res = await fetch(`${BASE}/faculty/notifications`, {
        headers: getAuthHeaders(),
    });
    return res.json();
}