// Faculty view logic

async function loadRoster(classListingId) {
    const data = await getRoster(classListingId);
    const container = document.getElementById("roster-list");
    container.innerHTML = "";

    data.forEach(student => {
        const div = document.createElement("div");
        div.innerHTML = `${student.name} (${student.email})
            <input type="text" placeholder="Grade" id="grade-input-${student.id}">
            <button onclick="handleSubmitGrade(${student.id}, ${classListingId})">Submit</button>`;
        container.appendChild(div);
    });
}

async function handleSubmitGrade(studentId, classListingId) {
    const grade = document.getElementById(`grade-input-${studentId}`).value;
    try {
        await submitGrade(studentId, classListingId, grade);
        alert("Grade submitted!");
    } catch (err) {
        alert("Grade submission failed.");
    }
}

async function handleSubmitBatch(classListingId) {
    const inputs = document.querySelectorAll("[id^='grade-input-']");
    const grades = [];
    inputs.forEach(input => {
        const studentId = input.id.replace("grade-input-", "");
        if (input.value) {
            grades.push({ studentId: Number(studentId), grade: input.value });
        }
    });

    try {
        await submitBatchGrades(classListingId, grades);
        alert("Batch grades submitted!");
    } catch (err) {
        alert("Batch submission failed.");
    }
}

async function handleChangeRequest() {
    const courseId = document.getElementById("change-course-id").value;
    const changes = {
        description: document.getElementById("change-description").value
    };

    try {
        await submitChangeRequest(courseId, changes);
        alert("Change request submitted!");
    } catch (err) {
        alert("Change request failed.");
    }
}

async function loadFacultyNotifications() {
    const data = await getFacultyNotifications();
    const container = document.getElementById("faculty-notifications-list");
    container.innerHTML = "";

    data.forEach(n => {
        const div = document.createElement("div");
        div.textContent = n.message;
        container.appendChild(div);
    });
}

function initFacultyView() {
    document.getElementById("load-roster-btn").addEventListener("click", () => {
        const classListingId = document.getElementById("roster-class-id").value;
        loadRoster(classListingId);
    });

    document.getElementById("submit-batch-btn").addEventListener("click", () => {
        const classListingId = document.getElementById("roster-class-id").value;
        handleSubmitBatch(classListingId);
    });

    document.getElementById("change-request-btn").addEventListener("click", handleChangeRequest);

    loadFacultyNotifications();
}