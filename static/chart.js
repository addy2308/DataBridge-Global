let chartInstance = null;

async function loadCountries() {
    const res = await fetch('/api/countries');
    const countries = await res.json();
    const select = document.getElementById('countrySelect');
    select.innerHTML = '<option value="">-- Select Country --</option>';
    countries.forEach(c => {
        const option = document.createElement('option');
        option.value = c.code;
        option.textContent = `${c.name} (${c.code})`;
        select.appendChild(option);
    });
}

async function loadHistory(countryCode) {
    const res = await fetch(`/api/history/${countryCode}`);
    if (!res.ok) return;
    const data = await res.json();
    if (chartInstance) chartInstance.destroy();
    const ctx = document.getElementById('trendChart').getContext('2d');
    chartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels: data.years,
            datasets: [{
                label: 'Malnutrition (%)',
                data: data.values,
                borderColor: '#00c6fb',
                backgroundColor: 'rgba(0,198,251,0.1)',
                tension: 0.3,
                fill: true,
                pointBackgroundColor: '#005bea',
                pointBorderColor: '#fff',
                pointRadius: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: { labels: { color: '#fff' } }
            },
            scales: {
                y: { grid: { color: 'rgba(255,255,255,0.1)' }, ticks: { color: '#fff' } },
                x: { grid: { color: 'rgba(255,255,255,0.1)' }, ticks: { color: '#fff' } }
            }
        }
    });
}

async function predict() {
    const select = document.getElementById('countrySelect');
    const countryCode = select.value;
    if (!countryCode) return;

    const resultDiv = document.getElementById('result');
    const riskBadge = document.getElementById('riskBadge');
    const confidenceSpan = document.getElementById('confidence');
    const crisisText = document.getElementById('crisisText');
    const countryNameSpan = document.getElementById('countryName');

    resultDiv.classList.remove('hidden');
    riskBadge.textContent = 'Loading...';
    confidenceSpan.textContent = '';

    const res = await fetch(`/predict?country=${countryCode}`);
    const data = await res.json();
    if (data.error) {
        crisisText.textContent = `Error: ${data.error}`;
        return;
    }

    const risk = data.risk_level;
    riskBadge.textContent = risk;
    riskBadge.setAttribute('data-risk', risk);
    confidenceSpan.textContent = `Confidence: ${(data.confidence*100).toFixed(1)}%`;
    crisisText.innerHTML = data.crisis_risk_next_year ? 
        `⚠️ CRISIS LIKELY next year! Immediate action recommended.` : 
        `✅ Low risk of crisis next year. Continue monitoring.`;
    countryNameSpan.textContent = countryCode;
    await loadHistory(countryCode);
}

document.getElementById('predictBtn').addEventListener('click', predict);
loadCountries();