const BASE = "http://localhost:8000";

// Non-blocking toast notifications, replacing alert() across the app.
// type is "success" (default) or "error".
function showToast(message, type = "success") {
    const container = document.getElementById("toast-container");
    if (!container) {
        // Fallback for any view that hasn't been updated to include
        // the toast container yet.
        alert(message);
        return;
    }
    const toast = document.createElement("div");
    toast.className = `toast ${type}`;
    toast.textContent = message;
    container.appendChild(toast);
    setTimeout(() => toast.remove(), 4000);
}

function logout() {
    sessionStorage.removeItem("user");
    window.location.reload();
}

function getAuthHeaders() {
    const user = JSON.parse(sessionStorage.getItem("user") || "{}");
    return {
        "X-User-ID": user.id,
        "X-User-Role": user.role,
        "Content-Type": "application/json"
    };
}

// Shared fetch wrapper. Every API function below goes through this.
// fetch() only rejects on network-level failures — it does NOT throw
// for 4xx/5xx HTTP status codes, so a 409 or 500 response was silently
// treated as success everywhere, and every caller's catch block never
// fired no matter what the server actually said. This throws explicitly
// whenever res.ok is false, so real errors are finally real errors.
async function request(url, options = {}) {
    const res = await fetch(url, options);
    let body = null;
    try {
        body = await res.json();
    } catch {
        // response had no JSON body (e.g. a 204 No Content)
    }
    if (!res.ok) {
        const message = body && body.error ? body.error : `Request failed with status ${res.status}`;
        throw new Error(message);
    }
    return body;
}


async function login(email) {
    return request(`${BASE}/users/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email })
    });
}


// Student API Calls

async function getCourses(filters = {}) {
    const params = new URLSearchParams(filters).toString();
    return request(`${BASE}/student/courses?${params}`, {
        headers: getAuthHeaders()
    });
}

async function getCourseDetail(courseId) {
    return request(`${BASE}/student/courses/${courseId}`, {
        headers: getAuthHeaders()
    });
}

async function enrolStudent(classListingId) {
    return request(`${BASE}/student/enrolments`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify({ class_listing_id: classListingId })
    });
}

async function dropClass(enrolmentId) {
    return request(`${BASE}/student/enrolments/${enrolmentId}`, {
        method: "DELETE",
        headers: getAuthHeaders()
    });
}

async function getSchedule() {
    return request(`${BASE}/student/schedule`, {
        headers: getAuthHeaders()
    });
}

async function getAcademicProgress() {
    return request(`${BASE}/student/progress`, {
        headers: getAuthHeaders()
    });
}

async function getStudentNotifications() {
    return request(`${BASE}/student/notifications`, {
        headers: getAuthHeaders()
    });
}


// Faculty API Calls

async function getRoster(classListingId) {
    return request(`${BASE}/faculty/roster/${classListingId}`, {
        headers: getAuthHeaders()
    });
}

async function submitGrade(enrolmentId, value) {
    return request(`${BASE}/faculty/grades`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify({ enrolment_id: enrolmentId, value: value })
    });
}

async function submitBatchGrades(classListingId, grades) {
    return request(`${BASE}/faculty/grades/batch`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify({ class_listing_id: classListingId, grades: grades })
    });
}

async function submitChangeRequest(classListingId, changeType, details) {
    return request(`${BASE}/faculty/change-requests`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify({
            class_listing_id: classListingId,
            change_type: changeType,
            details: details
        })
    });
}

async function getFacultyNotifications() {
    return request(`${BASE}/faculty/notifications`, {
        headers: getAuthHeaders()
    });
}


// Admin API Calls

async function createUser(userData) {
    return request(`${BASE}/admin/users`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify(userData)
    });
}

async function updateUser(userId, userData) {
    return request(`${BASE}/admin/users/${userId}`, {
        method: "PUT",
        headers: getAuthHeaders(),
        body: JSON.stringify(userData)
    });
}

async function deactivateUser(userId) {
    return request(`${BASE}/admin/users/${userId}`, {
        method: "DELETE",
        headers: getAuthHeaders()
    });
}

async function createCourse(courseData) {
    return request(`${BASE}/admin/courses`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify(courseData)
    });
}

async function updateCourse(courseId, courseData) {
    return request(`${BASE}/admin/courses/${courseId}`, {
        method: "PUT",
        headers: getAuthHeaders(),
        body: JSON.stringify(courseData)
    });
}

async function deleteCourse(courseId) {
    return request(`${BASE}/admin/courses/${courseId}`, {
        method: "DELETE",
        headers: getAuthHeaders()
    });
}

async function createClassListing(classData) {
    return request(`${BASE}/admin/class-listings`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify(classData)
    });
}

async function updateClassListing(classListingId, classListingData) {
    return request(`${BASE}/admin/class-listings/${classListingId}`, {
        method: "PUT",
        headers: getAuthHeaders(),
        body: JSON.stringify(classListingData)
    });
}

async function deleteClassListing(classListingId) {
    return request(`${BASE}/admin/class-listings/${classListingId}`, {
        method: "DELETE",
        headers: getAuthHeaders()
    });
}

async function getPendingChangeRequests() {
    return request(`${BASE}/admin/change-requests/pending`, {
        headers: getAuthHeaders()
    });
}

async function rejectChangeRequest(requestId) {
    return request(`${BASE}/admin/change-requests/${requestId}/reject`, {
        method: "PUT",
        headers: getAuthHeaders()
    });
}

async function createProgram(programData) {
    return request(`${BASE}/admin/programs`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify(programData)
    });
}

async function updateProgram(programId, programData) {
    return request(`${BASE}/admin/programs/${programId}`, {
        method: "PUT",
        headers: getAuthHeaders(),
        body: JSON.stringify(programData)
    });
}

async function enrolOverride(studentId, classListingId) {
    return request(`${BASE}/admin/enrolments/override`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify({ student_id: studentId, class_listing_id: classListingId })
    });
}

async function approveGrade(gradeId) {
    return request(`${BASE}/admin/grades/${gradeId}/approve`, {
        method: "PUT",
        headers: getAuthHeaders()
    });
}

async function getPendingGrades() {
    return request(`${BASE}/admin/grades/pending`, {
        headers: getAuthHeaders()
    });
}

async function approveChangeRequest(requestId) {
    return request(`${BASE}/admin/change-requests/${requestId}/approve`, {
        method: "PUT",
        headers: getAuthHeaders()
    });
}

async function getEnrolmentReport(filters = {}) {
    const params = new URLSearchParams(filters).toString();
    return request(`${BASE}/admin/reports/enrolment?${params}`, {
        headers: getAuthHeaders()
    });
}

async function getWorkloadReport(filters = {}) {
    const params = new URLSearchParams(filters).toString();
    return request(`${BASE}/admin/reports/workload?${params}`, {
        headers: getAuthHeaders()
    });
}

async function getPopularityReport() {
    return request(`${BASE}/admin/reports/popularity`, {
        headers: getAuthHeaders()
    });
}

async function getCapacityReport(threshold, department = null) {
    const params = new URLSearchParams({ threshold });
    if (department) params.append("department", department);
    return request(`${BASE}/admin/reports/capacity?${params}`, {
        headers: getAuthHeaders()
    });
}

async function getAdminNotifications() {
    return request(`${BASE}/admin/notifications`, {
        headers: getAuthHeaders()
    });
}
