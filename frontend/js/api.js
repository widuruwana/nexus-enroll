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


async function getNotifications() {
    const res = await fetch(`${BASE}/student/notifications`, {
        headers: getAuthHeaders()
    });
    return res.json();
}


