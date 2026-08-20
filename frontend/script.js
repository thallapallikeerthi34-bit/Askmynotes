async function askQuestion() {
    const question = document.getElementById("question").value.trim();
    const fileInput = document.getElementById("file");
    const answer = document.getElementById("answer");

    if (!question) {
        answer.innerText = "Please enter a question.";
        return;
    }

    if (!fileInput.files.length) {
        answer.innerText = "Please choose a .txt notes file.";
        return;
    }

    answer.innerText = "Reading your notes...";

    try {
        const notes = await fileInput.files[0].text();

        const response = await fetch("http://127.0.0.1:8001/predict", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                question: question,
                notes: notes
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Request failed");
        }

        answer.innerText = data.answer;
    } catch (error) {
        console.error(error);
        answer.innerText = "Error: " + error.message;
    }
}