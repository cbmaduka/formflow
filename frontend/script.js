
const form = document.getElementById("feedback-form");
const message = document.getElementById("message");
const feedbackList = document.getElementById("feedback-list");
const versionDisplay = document.getElementById("app-version");
const submitButton = document.getElementById("submit-button");

function showMessage(text, type) {
    message.textContent = text;
    message.className = type;
}

async function loadVersion() {
    try {
        const response = await fetch("/api/version", {
            cache: "no-store"
        });

        if (!response.ok) {
            throw new Error("Version unavailable");
        }

        const data = await response.json();

        versionDisplay.textContent =
            "Version: " + data.version;

    } catch (error) {
        versionDisplay.textContent = "Version: Unavailable";
    }
}

async function loadFeedback() {
    try {
        const response = await fetch("/api/feedback");

        if (!response.ok) {
            throw new Error("Unable to load feedback");
        }

        const data = await response.json();

        feedbackList.replaceChildren();

        if (data.length === 0) {
            const emptyMessage = document.createElement("p");
            emptyMessage.textContent = "No feedback submitted yet.";
            feedbackList.appendChild(emptyMessage);
            return;
        }

        data.forEach(item => {
            const entry = document.createElement("div");
            entry.className = "feedback-item";

            const name = document.createElement("h3");
            name.textContent = item.name;

            const feedback = document.createElement("p");
            feedback.textContent = item.feedback;

            const date = document.createElement("small");
            date.textContent = item.created_at
                ? new Date(item.created_at).toLocaleString()
                : "";

            entry.append(name, feedback, date);
            feedbackList.appendChild(entry);
        });

    } catch (error) {
        feedbackList.textContent =
            "Feedback is currently unavailable.";
    }
}

form.addEventListener("submit", async function(event) {
    event.preventDefault();

    const feedbackData = {
        name: document.getElementById("name").value.trim(),
        email: document.getElementById("email").value.trim(),
        feedback: document.getElementById("feedback").value.trim()
    };

    if (!feedbackData.name || !feedbackData.email ||
        !feedbackData.feedback) {
        showMessage("Please complete all fields.", "error");
        return;
    }

    submitButton.disabled = true;

    try {
        const response = await fetch("/api/feedback", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(feedbackData)
        });

        if (!response.ok) {
            throw new Error("Submission failed");
        }

        showMessage(
            "Feedback submitted successfully!",
            "success"
        );

        form.reset();
        await loadFeedback();

    } catch (error) {
        showMessage(
            "Unable to submit feedback. Please try again.",
            "error"
        );
    } finally {
        submitButton.disabled = false;
    }
});

loadVersion();
loadFeedback();
