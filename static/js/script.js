const form = document.getElementById("resumeForm");
const loading = document.getElementById("loading");
const button = document.getElementById("analyzeBtn");

if (form) {
    form.addEventListener("submit", function () {

        loading.style.display = "block";

        button.disabled = true;

        button.innerHTML = "Analyzing...";

    });
}