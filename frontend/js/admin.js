// Admin view logic

async function handleCreateUser() {
    const userData = {
        name: document.getElementById("user-name").value,
        email: document.getElementById("user-email").value,
        role: document.getElementById("user-role").value
    };
    try {
        await createUser(userData);
        alert("User created!");
    } catch (err) {
        alert(`User creation failed: ${err.message}`);
    }
}

async function handleDeactivateUser() {
    const userId = document.getElementById("deactivate-user-id").value;
    try {
        await deactivateUser(Number(userId));
        alert("User deactivated!");
    } catch (err) {
        alert(`Deactivation failed: ${err.message}`);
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
        alert("Course created!");
    } catch (err) {
        alert(`Course creation failed: ${err.message}`);
    }
}

async function handleDeleteCourse() {
    const courseId = document.getElementById("delete-course-id").value;
    try {
        await deleteCourse(Number(courseId));
        alert("Course deleted!");
    } catch (err) {
        alert(`Deletion failed: ${err.message}`);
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
        alert("Class listing created!");
    } catch (err) {
        alert(`Class listing creation failed: ${err.message}`);
    }
}

async function handleDeleteClassListing() {
    const classListingId = document.getElementById("delete-listing-id").value;
    try {
        await deleteClassListing(Number(classListingId));
        alert("Class listing deleted!");
    } catch (err) {
        alert(`Class listing deletion failed: ${err.message}`);
    }
}

async function handleEnrolOverride() {
    const studentId = document.getElementById("override-student-id").value;
    const classListingId = document.getElementById("override-class-id").value;
    try {
        await enrolOverride(Number(studentId), Number(classListingId));
        alert("Override enrolled!");
    } catch (err) {
        alert(`Override failed: ${err.message}`);
    }
}

async function handleApproveGrade() {
    const gradeId = document.getElementById("approve-grade-id").value;
    try {
        await approveGrade(Number(gradeId));
        alert("Grade approved!");
    } catch (err) {
        alert(`Approval failed: ${err.message}`);
    }
}

async function handleApproveChangeRequest() {
    const requestId = document.getElementById("approve-request-id").value;
    try {
        await approveChangeRequest(Number(requestId));
        alert("Change request approved!");
    } catch (err) {
        alert(`Approval failed: ${err.message}`);
    }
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

    const container = document.getElementById("report-output");
    container.textContent = JSON.stringify(data, null, 2);
}

async function loadAdminNotifications() {
    const data = await getAdminNotifications();
    const container = document.getElementById("admin-notifications-list");
    container.innerHTML = "";

    data.notifications.forEach(n => {
        const div = document.createElement("div");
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
        alert("Change request approved!");
        await loadPendingChangeRequests();
    } catch (err) {
        alert(`Approval failed: ${err.message}`);
    }
}

async function handleRejectChangeRequest(requestId) {
    try {
        await rejectChangeRequest(requestId);
        alert("Change request rejected!");
        await loadPendingChangeRequests();
    } catch (err) {
        alert(`Rejection failed: ${err.message}`);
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
    document.getElementById("approve-grade-btn").addEventListener("click", handleApproveGrade);
    document.getElementById("approve-request-btn").addEventListener("click", handleApproveChangeRequest);

    document.getElementById("report-enrolment-btn").addEventListener("click", () => loadReport("enrolment"));
    document.getElementById("report-workload-btn").addEventListener("click", () => loadReport("workload"));
    document.getElementById("report-popularity-btn").addEventListener("click", () => loadReport("popularity"));
    document.getElementById("report-capacity-btn").addEventListener("click", () => loadReport("capacity"));

    loadAdminNotifications();
    loadPendingChangeRequests();
}
