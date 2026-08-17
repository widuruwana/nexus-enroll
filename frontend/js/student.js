// Student view logic

async function loadCourses(filters = {}) {
    const data = await getCourses(filters);
    const container = document.getElementById("course-list");
    container.innerHTML = "";

    data.forEach(course => {
        const div = document.createElement("div");
        div.innerHTML = `<strong>${course.name}</strong> (${course.course_number}) - ${course.department}`;

        course.class_listings.forEach(cl => {
            const btn = document.createElement("button");
            btn.textContent = `Enrol - ${cl.instructor_name} (${cl.schedule}) [${cl.seats_available}/${cl.capacity} seats]`;
            btn.addEventListener("click", () => handleEnrol(cl.id));
            div.appendChild(document.createElement("br"));
            div.appendChild(btn);
        });

        container.appendChild(div);
        container.appendChild(document.createElement("hr"));
    });
}

async function handleEnrol(classListingId) {
    // student_id no longer needs to be read here — the backend derives it
    // from the X-User-ID header automatically.
    try {
        await enrolStudent(classListingId);
        alert("Enrolled successfully!");
        loadSchedule();
        loadCourses();
    } catch (err) {
        alert("Enrolment failed.");
    }
}

async function handleDrop(enrolmentId) {
    try {
        await dropClass(enrolmentId);
        alert("Dropped successfully!");
        loadSchedule();
    } catch (err) {
        alert("Drop failed.");
    }
}

async function loadSchedule() {
    const data = await getSchedule();
    const container = document.getElementById("schedule-list");
    container.innerHTML = "";

    data.enrolments.forEach(e => {
        const div = document.createElement("div");
        div.innerHTML = `${e.course_name} (${e.course_number}) - ${e.status}
            ${e.status === "enrolled" || e.status === "waitlisted"
                ? `<button onclick="handleDrop(${e.enrolment_id})">Drop</button>`
                : ""}`;
        container.appendChild(div);
    });
}

async function loadProgress() {
    const data = await getAcademicProgress();
    const container = document.getElementById("progress-list");
    container.innerHTML = `
        <p>Program: ${data.program_name}</p>
        <p>Credits: ${data.total_credits_completed} / ${data.total_credits_required}</p>
        <h4>Completed</h4>
        <ul>${data.completed_courses.map(c => `<li>${c.course_name} - ${c.grade}</li>`).join("")}</ul>
        <h4>Remaining</h4>
        <ul>${data.remaining_courses.map(c => `<li>${c.course_name}</li>`).join("")}</ul>
    `;
}

async function loadStudentNotifications() {
    const data = await getStudentNotifications();
    const container = document.getElementById("student-notifications-list");
    container.innerHTML = "";

    data.notifications.forEach(n => {
        const div = document.createElement("div");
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
