// Admin view logic

async function handleCreateUser() {
    const userData = {
        name: document.getElementById("user-name").value,
        email: document.getElementById("user-email").value,
        role: document.getElementById("user-role").value
    };
    try {
        await createUser(userData);
        showToast("User created!", "success");
    } catch (err) {
        showToast(`User creation failed: ${err.message}`, "error");
    }
}

async function handleDeactivateUser() {
    const userId = document.getElementById("deactivate-user-id").value;
    try {
        await deactivateUser(Number(userId));
        showToast("User deactivated!", "success");
    } catch (err) {
        showToast(`Deactivation failed: ${err.message}`, "error");
    }
}

async function handleCreateCourse() {
    const courseData = {
        name: document.getElementById("course-name").value,
        course_number: document.getElementById("course-number").value,
        department: document.getElementById("course-department").value,
        description: document.getElementById("course-description").value,
        credits: Number(document.getElementById("course-credits").value),
        prerequisite_ids: []
    };
    try {
        await createCourse(courseData);
        showToast("Course created!", "success");
    } catch (err) {
        showToast(`Course creation failed: ${err.message}`, "error");
    }
}

async function handleDeleteCourse() {
    const courseId = document.getElementById("delete-course-id").value;
    try {
        await deleteCourse(Number(courseId));
        showToast("Course deleted!", "success");
    } catch (err) {
        showToast(`Deletion failed: ${err.message}`, "error");
    }
}

async function handleCreateClassListing() {
    const listingData = {
        course_id: Number(document.getElementById("listing-course-id").value),
        instructor_id: Number(document.getElementById("listing-instructor-id").value),
        semester: document.getElementById("listing-semester").value,
        schedule: document.getElementById("listing-schedule").value,
        room: document.getElementById("listing-room").value,
        capacity: Number(document.getElementById("listing-capacity").value)
    };
    try {
        await createClassListing(listingData);
        showToast("Class listing created!", "success");
    } catch (err) {
        showToast(`Class listing creation failed: ${err.message}`, "error");
    }
}

async function handleDeleteClassListing() {
    const classListingId = document.getElementById("delete-listing-id").value;
    try {
        await deleteClassListing(Number(classListingId));
        showToast("Class listing deleted!", "success");
    } catch (err) {
        showToast(`Class listing deletion failed: ${err.message}`, "error");
    }
}

async function handleEnrolOverride() {
    const studentId = document.getElementById("override-student-id").value;
    const classListingId = document.getElementById("override-class-id").value;
    try {
        await enrolOverride(Number(studentId), Number(classListingId));
        showToast("Override enrolled!", "success");
    } catch (err) {
        showToast(`Override failed: ${err.message}`, "error");
    }
}

function renderPendingGradeRow(grade) {
    const row = document.createElement("div");
    row.className = "grade-row";

    row.innerHTML = `
        <div class="grade-info">
            <span class="student-name">${grade.student_name}</span>
            <span class="course-info">${grade.course_name} (${grade.course_number}) &middot; ${grade.semester}</span>
        </div>
        <span class="grade-value">${grade.value}</span>
        <button>Approve</button>
    `;

    row.querySelector("button").onclick = () => handleApproveGrade(grade.grade_id);

    return row;
}

async function loadPendingGrades() {
    const container = document.getElementById("pending-grades");
    container.replaceChildren();

    try {
        const grades = await getPendingGrades();

        if (!grades || grades.length === 0) {
            container.innerHTML = "<p class='empty-text'>No pending grades.</p>";
            return;
        }

        const list = document.createElement("div");
        list.className = "pending-grades-list";

        grades.forEach(g => list.appendChild(renderPendingGradeRow(g)));
        container.appendChild(list);
    } catch (err) {
        container.innerHTML = `<p class="error">Failed to load pending grades: ${err.message}</p>`;
    }
}

async function handleApproveGrade(gradeId) {
    try {
        await approveGrade(gradeId);
        showToast("Grade approved!", "success");
        await loadPendingGrades();
    } catch (err) {
        showToast(`Approval failed: ${err.message}`, "error");
    }
}

// Renders an array of flat objects as a table. Falls back to a JSON
// dump for anything that isn't a non-empty array of objects, so no
// report shape is ever left unrenderable.
function renderReportOutput(data) {
    const container = document.getElementById("report-output-wrap");
    container.innerHTML = "";

    if (!Array.isArray(data) || data.length === 0 || typeof data[0] !== "object") {
        const pre = document.createElement("pre");
        pre.id = "report-output";
        pre.textContent = JSON.stringify(data, null, 2);
        container.appendChild(pre);
        return;
    }

    const wrap = document.createElement("div");
    wrap.className = "data-table-wrap";
    const table = document.createElement("table");
    const columns = Object.keys(data[0]);
    // A column is numeric if every non-null value in it is a number -
    // used to right-align the column and format its values consistently,
    // instead of numbers sitting left-aligned with ragged decimal lengths.
    const isNumericCol = c => data.every(row => row[c] === null || typeof row[c] === "number");

    const thead = document.createElement("thead");
    thead.innerHTML = `<tr>${columns.map(c =>
        `<th${isNumericCol(c) ? ' class="num-cell"' : ''}>${c.replace(/_/g, " ")}</th>`
    ).join("")}</tr>`;
    table.appendChild(thead);

    const tbody = document.createElement("tbody");
    data.forEach(row => {
        const tr = document.createElement("tr");
        tr.innerHTML = columns.map(c => {
            const value = row[c];
            const numeric = isNumericCol(c);
            let display = value === null || value === undefined ? "—" : value;
            if (typeof value === "number" && !Number.isInteger(value)) {
                display = value.toFixed(2);
            }
            return `<td${numeric ? ' class="num-cell"' : ''}>${display}</td>`;
        }).join("");
        tbody.appendChild(tr);
    });
    table.appendChild(tbody);

    wrap.appendChild(table);
    container.appendChild(wrap);
}

async function loadReport(reportType) {
    let data;

    if (reportType === "enrolment") {
        data = await getEnrolmentReport();
    } else if (reportType === "workload") {
        data = await getWorkloadReport();
    } else if (reportType === "popularity") {
        data = await getPopularityReport();
    } else if (reportType === "capacity") {
        // threshold is required by the backend — previously never collected
        // anywhere in the UI, so this report could never actually be run.
        const thresholdInput = document.getElementById("capacity-threshold").value;
        const threshold = thresholdInput ? Number(thresholdInput) : 0.9;
        data = await getCapacityReport(threshold);
    }

    renderReportOutput(data);
}

async function loadAdminNotifications() {
    const data = await getAdminNotifications();
    const container = document.getElementById("admin-notifications-list");
    container.innerHTML = "";

    if (!data.notifications || data.notifications.length === 0) {
        container.innerHTML = "<p class='empty-text'>No notifications yet.</p>";
        return;
    }

    data.notifications.forEach(n => {
        const div = document.createElement("div");
        div.className = "notification-item";
        div.textContent = n.message;
        container.appendChild(div);
    });
}

function renderChangeRequestCard(req) {
    const card = document.createElement("div");
    card.className = "change-request-card";

    card.innerHTML = `
        <div class="cr-header">
            <strong>#REQ-${req.id}</strong>
            <span class="cr-badge">${req.change_type}</span>
        </div>
        <div class="cr-body">
            <p><strong>Faculty:</strong> ${req.faculty_id} | <strong>Class:</strong> ${req.class_listing_id}</p>
            <p class="cr-details"></p>
        </div>
        <div class="cr-actions">
            <button class="btn-approve">Approve</button>
            <button class="btn-reject">Reject</button>
        </div>
    `;

    card.querySelector(".cr-details").textContent = req.details;

    card.querySelector(".btn-approve").onclick = () => handleApproveChangeRequest(req.id);
    card.querySelector(".btn-reject").onclick = () => handleRejectChangeRequest(req.id);

    return card;
}

async function loadPendingChangeRequests() {
    const container = document.getElementById("pending-change-requests");
    container.replaceChildren();

    try {
        const requests = await getPendingChangeRequests();

        if (!requests || requests.length === 0) {
            container.innerHTML = "<p class='empty-text'>No pending change requests.</p>";
            return;
        }

        const grid = document.createElement("div");
        grid.className = "change-requests-grid";

        requests.forEach(req => grid.appendChild(renderChangeRequestCard(req)));
        container.appendChild(grid);
    } catch (err) {
        container.innerHTML = `<p class="error">Failed to load requests: ${err.message}</p>`;
    }
}

async function handleApproveChangeRequest(requestId) {
    try {
        await approveChangeRequest(requestId);
        showToast("Change request approved!", "success");
        await loadPendingChangeRequests();
    } catch (err) {
        showToast(`Approval failed: ${err.message}`, "error");
    }
}

async function handleRejectChangeRequest(requestId) {
    try {
        await rejectChangeRequest(requestId);
        showToast("Change request rejected!", "success");
        await loadPendingChangeRequests();
    } catch (err) {
        showToast(`Rejection failed: ${err.message}`, "error");
    }
}

function initAdminView() {
    document.getElementById("create-user-btn").addEventListener("click", handleCreateUser);
    document.getElementById("deactivate-user-btn").addEventListener("click", handleDeactivateUser);
    document.getElementById("create-course-btn").addEventListener("click", handleCreateCourse);
    document.getElementById("delete-course-btn").addEventListener("click", handleDeleteCourse);
    document.getElementById("create-listing-btn").addEventListener("click", handleCreateClassListing);
    document.getElementById("delete-listing-btn").addEventListener("click", handleDeleteClassListing);
    document.getElementById("override-btn").addEventListener("click", handleEnrolOverride);

    document.getElementById("report-enrolment-btn").addEventListener("click", () => loadReport("enrolment"));
    document.getElementById("report-workload-btn").addEventListener("click", () => loadReport("workload"));
    document.getElementById("report-popularity-btn").addEventListener("click", () => loadReport("popularity"));
    document.getElementById("report-capacity-btn").addEventListener("click", () => loadReport("capacity"));

    loadAdminNotifications();
    loadPendingGrades();
    loadPendingChangeRequests();
}
