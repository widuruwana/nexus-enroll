// Faculty view logic

async function loadRoster(classListingId) {
    const data = await getRoster(classListingId);
    const container = document.getElementById("roster-list");
    container.innerHTML = "";

    if (!data.students || data.students.length === 0) {
        container.innerHTML = "<p class='empty-text'>No students enrolled in this class listing.</p>";
        return;
    }

    const wrap = document.createElement("div");
    wrap.className = "data-table-wrap";
    const table = document.createElement("table");
    table.innerHTML = `
        <thead>
            <tr><th>Student</th><th>Email</th><th>Grade</th><th>Status</th><th></th></tr>
        </thead>
    `;
    const tbody = document.createElement("tbody");

    data.students.forEach(student => {
        const alreadyGraded = student.grade !== null;
        const tr = document.createElement("tr");
        tr.innerHTML = `
            <td>${student.name}</td>
            <td>${student.email}</td>
            <td>
                <input type="text" placeholder="Grade" id="grade-input-${student.enrolment_id}"
                    value="${alreadyGraded ? student.grade : ''}" ${alreadyGraded ? 'disabled' : ''}>
            </td>
            <td>${alreadyGraded
                ? `<span class="badge badge-${student.grade_state.toLowerCase()}">${student.grade_state}</span> <span class="empty-text">(ID: ${student.grade_id})</span>`
                : "<span class='empty-text'>Not graded</span>"}</td>
            <td></td>
        `;
        const btn = document.createElement("button");
        btn.textContent = "Submit";
        btn.disabled = alreadyGraded;
        btn.addEventListener("click", () => handleSubmitGrade(student.enrolment_id, classListingId));
        tr.lastElementChild.appendChild(btn);
        tbody.appendChild(tr);
    });

    table.appendChild(tbody);
    wrap.appendChild(table);
    container.appendChild(wrap);
}

async function handleSubmitGrade(enrolmentId, classListingId) {
    const input = document.getElementById(`grade-input-${enrolmentId}`);
    const value = input.value;
    try {
        await submitGrade(enrolmentId, value);
        showToast("Grade submitted!", "success");
        await loadRoster(classListingId);
    } catch (err) {
        showToast(`Grade submission failed: ${err.message}`, "error");
    }
}

async function handleSubmitBatch(classListingId) {
    const inputs = document.querySelectorAll("[id^='grade-input-']");
    const grades = [];
    inputs.forEach(input => {
        if (input.disabled) return;
        const enrolmentId = input.id.replace("grade-input-", "");
        if (input.value) {
            grades.push({ enrolment_id: Number(enrolmentId), value: input.value });
        }
    });

    try {
        await submitBatchGrades(classListingId, grades);
        showToast("Batch grades submitted!", "success");
        await loadRoster(classListingId);
    } catch (err) {
        showToast(`Batch submission failed: ${err.message}`, "error");
    }
}

async function handleChangeRequest() {
    // Previously read a "Course ID" field and sent it as courseId, but a
    // change request is submitted against a ClassListing, not a Course.
    // The field and variable are now correctly named to match.
    const classListingId = document.getElementById("change-class-listing-id").value;
    const details = document.getElementById("change-description").value;

    try {
        await submitChangeRequest(Number(classListingId), "description", details);
        showToast("Change request submitted!", "success");
    } catch (err) {
        showToast(`Change request failed: ${err.message}`, "error");
    }
}

async function loadFacultyNotifications() {
    const data = await getFacultyNotifications();
    const container = document.getElementById("faculty-notifications-list");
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

function initFacultyView() {
    document.getElementById("load-roster-btn").addEventListener("click", () => {
        const classListingId = document.getElementById("roster-class-id").value;
        loadRoster(Number(classListingId));
    });

    document.getElementById("submit-batch-btn").addEventListener("click", () => {
        const classListingId = document.getElementById("roster-class-id").value;
        handleSubmitBatch(Number(classListingId));
    });

    document.getElementById("change-request-btn").addEventListener("click", handleChangeRequest);

    loadFacultyNotifications();
}
