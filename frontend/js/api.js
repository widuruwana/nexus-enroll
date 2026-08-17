const BASE = "http://localhost:8000";

async function login(email) {
    const res = await fetch(`${BASE}/users/auth/login`, {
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

async function enrolStudent(classListingId) {
    // student_id is derived server-side from the X-User-ID header, not sent in the body.
    const res = await fetch(`${BASE}/student/enrolments`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify({ class_listing_id: classListingId })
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

async function submitGrade(enrolmentId, value) {
    const res = await fetch(`${BASE}/faculty/grades`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify({ enrolment_id: enrolmentId, value: value })
    });
    return res.json();
}

async function submitBatchGrades(classListingId, grades) {
    // grades is already an array of {enrolment_id, value} objects — matches
    // the backend's GradeBody model field names exactly.
    const res = await fetch(`${BASE}/faculty/grades/batch`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify({ class_listing_id: classListingId, grades: grades })
    });
    return res.json();
}

async function submitChangeRequest(classListingId, changeType, details) {
    // faculty_id is derived server-side from the X-User-ID header.
    const res = await fetch(`${BASE}/faculty/change-requests`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify({
            class_listing_id: classListingId,
            change_type: changeType,
            details: details
        })
    });
    return res.json();
}

async function getFacultyNotifications() {
    const res = await fetch(`${BASE}/faculty/notifications`, {
        headers: getAuthHeaders()
    });
    return res.json();
}


// Admin API Calls

async function createUser(userData) {
    const res = await fetch(`${BASE}/admin/users`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify(userData)
    });
    return res.json();
}

async function updateUser(userId, userData) {
    const res = await fetch(`${BASE}/admin/users/${userId}`, {
        method: "PUT",
        headers: getAuthHeaders(),
        body: JSON.stringify(userData)
    });
    return res.json();
}

async function deactivateUser(userId) {
    const res = await fetch(`${BASE}/admin/users/${userId}`, {
        method: "DELETE",
        headers: getAuthHeaders()
    });
    return res.json();
}

async function createCourse(courseData) {
    const res = await fetch(`${BASE}/admin/courses`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify(courseData)
    });
    return res.json();
}

async function updateCourse(courseId, courseData) {
    const res = await fetch(`${BASE}/admin/courses/${courseId}`, {
        method: "PUT",
        headers: getAuthHeaders(),
        body: JSON.stringify(courseData)
    });
    return res.json();
}

async function deleteCourse(courseId) {
    const res = await fetch(`${BASE}/admin/courses/${courseId}`, {
        method: "DELETE",
        headers: getAuthHeaders()
    });
    return res.json();
}

async function createClassListing(classData) {
    const res = await fetch(`${BASE}/admin/class-listings`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify(classData)
    });
    return res.json();
}

async function updateClassListing(classListingId, classListingData) {
    const res = await fetch(`${BASE}/admin/class-listings/${classListingId}`, {
        method: "PUT",
        headers: getAuthHeaders(),
        body: JSON.stringify(classListingData)
    });
    return res.json();
}

async function deleteClassListing(classListingId) {
    const res = await fetch(`${BASE}/admin/class-listings/${classListingId}`, {
        method: "DELETE",
        headers: getAuthHeaders()
    });
    return res.json();
}

async function createProgram(programData) {
    const res = await fetch(`${BASE}/admin/programs`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify(programData)
    });
    return res.json();
}

async function updateProgram(programId, programData) {
    const res = await fetch(`${BASE}/admin/programs/${programId}`, {
        method: "PUT",
        headers: getAuthHeaders(),
        body: JSON.stringify(programData)
    });
    return res.json();
}

async function enrolOverride(studentId, classListingId) {
    // admin_id is derived server-side from the X-User-ID header, not sent in the body.
    const res = await fetch(`${BASE}/admin/enrolments/override`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify({ student_id: studentId, class_listing_id: classListingId })
    });
    return res.json();
}

async function approveGrade(gradeId) {
    const res = await fetch(`${BASE}/admin/grades/${gradeId}/approve`, {
        method: "PUT",
        headers: getAuthHeaders()
    });
    return res.json();
}

async function approveChangeRequest(requestId) {
    const res = await fetch(`${BASE}/admin/change-requests/${requestId}/approve`, {
        method: "PUT",
        headers: getAuthHeaders()
    });
    return res.json();
}

async function getEnrolmentReport(filters = {}) {
    const params = new URLSearchParams(filters).toString();
    const res = await fetch(`${BASE}/admin/reports/enrolment?${params}`, {
        headers: getAuthHeaders()
    });
    return res.json();
}

async function getWorkloadReport(filters = {}) {
    const params = new URLSearchParams(filters).toString();
    const res = await fetch(`${BASE}/admin/reports/workload?${params}`, {
        headers: getAuthHeaders()
    });
    return res.json();
}

async function getPopularityReport() {
    // Real backend function takes no filters at all.
    const res = await fetch(`${BASE}/admin/reports/popularity`, {
        headers: getAuthHeaders()
    });
    return res.json();
}

async function getCapacityReport(threshold, department = null) {
    // threshold is required by the backend — previously never collected anywhere.
    const params = new URLSearchParams({ threshold });
    if (department) params.append("department", department);
    const res = await fetch(`${BASE}/admin/reports/capacity?${params}`, {
        headers: getAuthHeaders()
    });
    return res.json();
}

async function getAdminNotifications() {
    const res = await fetch(`${BASE}/admin/notifications`, {
        headers: getAuthHeaders()
    });
    return res.json();
}
