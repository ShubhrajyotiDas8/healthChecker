const toggle = document.getElementById("themeToggle");

toggle.addEventListener("click", () => {
    document.body.classList.toggle("dark");
});

function predictDisease() {
    const loader = document.getElementById("loader");
    const result = document.getElementById("result");

    loader.classList.remove("hidden");
    result.innerHTML = "";

    setTimeout(() => {
        loader.classList.add("hidden");

        result.innerHTML = "<h4>Predicted Disease: Flu</h4><p>Confidence: 82%</p>";

        createChart();
    }, 2000);
}

function createChart() {
    const ctx = document.getElementById('chart').getContext('2d');

    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Flu', 'Cold', 'Allergy', 'Covid'],
            datasets: [{
                label: 'Probability %',
                data: [82, 50, 35, 20],
            }]
        }
    });
}