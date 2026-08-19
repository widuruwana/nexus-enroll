// Student view logic

function statusBadge(status) {
    return `<span class="badge badge-${status}">${status}</span>`;
}

async function loadCourses(filters = {}) {
    const data = await getCourses(filters);
    const container = document.getElementById("course-list");
    container.innerHTML = "";

    if (!data || data.length === 0) {
        container.innerHTML = "<p class='empty-text'>No courses found.</p>";
        return;
    }

    data.forEach(course => {
        const card = document.createElement("div");
        card.className = "course-card";

        card.innerHTML = `
            <div class="course-card-header">
                <span class="course-name">${course.name}</span>
                <span class="course-number">${course.course_number}</span>
            </div>
            <div class="course-meta">${course.department}${course.credits ? ` &middot; ${course.credits} credits` : ""}</div>
        `;

        course.class_listings.forEach(cl => {
            const row = document.createElement("div");
            row.className = "listing-row";
            row.innerHTML = `
                <span class="listing-info">
                    ${cl.instructor_name} &middot; ${cl.schedule}
                    <span class="seats">(${cl.seats_available}/${cl.capacity} seats)</span>
                </span>
            `;
            const btn = document.createElement("button");
            btn.textContent = "Enrol";
            btn.addEventListener("click", () => handleEnrol(cl.id));
            row.appendChild(btn);
            card.appendChild(row);
        });

        if (course.class_listings.length === 0) {
            const empty = document.createElement("p");
            empty.className = "empty-text";
            empty.textContent = "No class listings offered yet.";
            card.appendChild(empty);
        }

        container.appendChild(card);
    });
}

async function handleEnrol(classListingId) {
    try {
        const enrolment = await enrolStudent(classListingId);
        showToast(
            enrolment.status === "waitlisted"
                ? "Class is full — added to the waitlist."
                : "Enrolled successfully!",
            "success"
        );
        await loadSchedule();
        await loadCourses();
    } catch (err) {
        showToast(`Enrolment failed: ${err.message}`, "error");
    }
}

async function handleDrop(enrolmentId) {
    try {
        await dropClass(enrolmentId);
        showToast("Dropped successfully!", "success");
        await loadSchedule();
        await loadCourses();
    } catch (err) {
        showToast(`Drop failed: ${err.message}`, "error");
    }
}

async function loadSchedule() {
    const data = await getSchedule();
    const container = document.getElementById("schedule-list");
    container.innerHTML = "";

    if (!data.enrolments || data.enrolments.length === 0) {
        container.innerHTML = "<p class='empty-text'>You have no enrolments yet.</p>";
        return;
    }

    const wrap = document.createElement("div");
    wrap.className = "data-table-wrap";
    const table = document.createElement("table");
    table.innerHTML = `
        <thead>
            <tr><th>Course</th><th>Schedule</th><th>Status</th><th></th></tr>
        </thead>
    `;
    const tbody = document.createElement("tbody");

    data.enrolments.forEach(e => {
        const tr = document.createElement("tr");
        tr.innerHTML = `
            <td>${e.course_name} (${e.course_number})</td>
            <td>${e.schedule || ""}</td>
            <td>${statusBadge(e.status)}</td>
            <td></td>
        `;
        if (e.status === "enrolled" || e.status === "waitlisted") {
            const btn = document.createElement("button");
            btn.textContent = "Drop";
            btn.addEventListener("click", () => handleDrop(e.enrolment_id));
            tr.lastElementChild.appendChild(btn);
        }
        tbody.appendChild(tr);
    });

    table.appendChild(tbody);
    wrap.appendChild(table);
    container.appendChild(wrap);
}

async function loadProgress() {
    const container = document.getElementById("progress-list");
    try {
        const data = await getAcademicProgress();
        const pct = data.total_credits_required
            ? Math.min(100, Math.round((data.total_credits_completed / data.total_credits_required) * 100))
            : 0;

        container.innerHTML = `
            <p><strong>Program:</strong> ${data.program_name}</p>
            <p>${data.total_credits_completed} / ${data.total_credits_required} credits completed</p>
            <div style="background:var(--bg-main); border-radius:8px; height:10px; overflow:hidden; margin-bottom:16px;">
                <div style="background:var(--primary); height:100%; width:${pct}%;"></div>
            </div>
            <h4>Completed</h4>
            ${data.completed_courses.length
                ? `<ul>${data.completed_courses.map(c => `<li>${c.course_name} &mdash; ${c.grade}</li>`).join("")}</ul>`
                : "<p class='empty-text'>No completed courses yet.</p>"}
            <h4>Remaining</h4>
            ${data.remaining_courses.length
                ? `<ul>${data.remaining_courses.map(c => `<li>${c.course_name}</li>`).join("")}</ul>`
                : "<p class='empty-text'>Nothing remaining.</p>"}
        `;
    } catch (err) {
        container.innerHTML = `<p class="empty-text">${err.message}</p>`;
    }
}

async function loadStudentNotifications() {
    const data = await getStudentNotifications();
    const container = document.getElementById("student-notifications-list");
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

function initStudentView() {
    document.getElementById("search-btn").addEventListener("click", () => {
        loadCourses({
            department: document.getElementById("search-department").value,
            keyword: document.getElementById("search-keyword").value
        });
    });

    loadCourses();
    loadSchedule();
    loadProgress();
    loadStudentNotifications();
}
