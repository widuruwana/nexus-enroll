// Faculty view logic

async function loadRoster(classListingId) {
    const data = await getRoster(classListingId);
    const container = document.getElementById("roster-list");
    container.innerHTML = "";

    data.students.forEach(student => {
        const div = document.createElement("div");
        const alreadyGraded = student.grade !== null;
        div.innerHTML = `${student.name} (${student.email})
            <input type="text" placeholder="Grade" id="grade-input-${student.enrolment_id}"
                value="${alreadyGraded ? student.grade : ''}" ${alreadyGraded ? 'disabled' : ''}>
            <button onclick="handleSubmitGrade(${student.enrolment_id}, ${classListingId})"
                ${alreadyGraded ? 'disabled' : ''}>Submit</button>`;
        container.appendChild(div);
    });
}

async function handleSubmitGrade(enrolmentId, classListingId) {
    const input = document.getElementById(`grade-input-${enrolmentId}`);
    const grade = input.value;
    try {
        await submitGrade(enrolmentId, grade);
        alert("Grade submitted!");
        input.disabled = true;
        input.nextElementSibling.disabled = true;  
    } catch (err) {
        alert("Grade submission failed.");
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