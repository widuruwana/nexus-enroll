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
    const user = JSON.parse(sessionStorage.getItem("user"));
    try {
        await enrolStudent(user.id, classListingId);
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

    data.filter(item => item.status !== "dropped").forEach(item => {
        const div = document.createElement("div");
        div.textContent = `${item.course_name} - ${item.schedule}`;
        const btn = document.createElement("button");
        btn.textContent = "Drop";
        btn.addEventListener("click", () => handleDrop(item.enrolment_id));
        div.appendChild(btn);
        container.appendChild(div);
    });
}

async function loadProgress() {
    const data = await getAcademicProgress();
    const container = document.getElementById("progress-list");
    container.innerHTML = "";

    data.completed_courses.forEach(c => {
        const div = document.createElement("div");
        div.textContent = `${c.course_name} - Grade: ${c.grade}`;
        container.appendChild(div);
    });
}

async function loadStudentNotifications() {
    const data = await getStudentNotifications();
    const container = document.getElementById("student-notifications-list");
    container.innerHTML = "";

    data.forEach(n => {
        const div = document.createElement("div");
        div.textContent = n.message;
        container.appendChild(div);
    });
}

function initStudentView() {
    document.getElementById("search-btn").addEventListener("click", () => {
        const filters = {
            department: document.getElementById("search-department").value,
            keyword: document.getElementById("search-keyword").value
        };
        loadCourses(filters);
    });

    loadCourses();
    loadSchedule();
    loadProgress();
    loadStudentNotifications();
}