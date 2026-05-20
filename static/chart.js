let chartInstance = null;
let importanceChart = null;
let map = null;
let currentCountry = null;
let countriesData = [];

// Initialize Leaflet map
function initMap() {
    if (!map) {
        map = L.map('map').setView([20, 0], 2);
        L.tileLayer('https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png', {
            attribution: '&copy; OpenStreetMap'
        }).addTo(map);
    }
}

// Load countries from backend and populate dropdown
async function loadCountries() {
    try {
        const res = await fetch('/api/countries');
        if (!res.ok) throw new Error();
        countriesData = await res.json();
        if (!countriesData.length) return;
        countriesData.sort((a, b) => a.name.localeCompare(b.name));
        renderCountryOptions(countriesData);
        const searchInput = document.getElementById('countrySearchInput');
        if (searchInput) {
            searchInput.addEventListener('input', (e) => {
                const term = e.target.value.toLowerCase();
                const filtered = countriesData.filter(c => 
                    c.name.toLowerCase().includes(term) || c.code.toLowerCase().includes(term)
                );
                renderCountryOptions(filtered);
            });
        }
    } catch (err) {
        console.error('Failed to load countries:', err);
    }
}

// Render country options in custom dropdown
function renderCountryOptions(countries) {
    const container = document.getElementById('countryOptions');
    if (!container) return;
    container.innerHTML = '';
    countries.forEach(c => {
        const div = document.createElement('div');
        div.className = 'country-option';
        div.textContent = `${c.name} (${c.code})`;
        div.onclick = () => {
            currentCountry = c.code;
            document.querySelector('.selected-country-text').textContent = c.name;
            document.getElementById('dropdownList').classList.remove('open');
        };
        container.appendChild(div);
    });
}

// Setup custom dropdown toggle and repositioning
function setupDropdown() {
    const header = document.getElementById('dropdownHeader');
    const list = document.getElementById('dropdownList');
    if (!header) return;
    header.onclick = (e) => {
        e.stopPropagation();
        const isOpen = list.classList.contains('open');
        list.classList.toggle('open');
        if (!isOpen) {
            const rect = list.getBoundingClientRect();
            if (rect.bottom > window.innerHeight) {
                list.style.top = 'auto';
                list.style.bottom = '100%';
                list.style.marginTop = '0';
                list.style.marginBottom = '0.5rem';
            } else {
                list.style.top = '100%';
                list.style.bottom = 'auto';
                list.style.marginTop = '0.5rem';
                list.style.marginBottom = '0';
            }
        }
    };
    document.addEventListener('click', () => {
        list.classList.remove('open');
        list.style.top = '';
        list.style.bottom = '';
    });
}

// Load historical trend data and render chart
async function loadHistory(countryCode, endYear = null) {
    const res = await fetch(`/api/history/${countryCode}`);
    if (!res.ok) return;
    const data = await res.json();
    let years = data.years, values = data.values;
    const slider = document.getElementById('yearSlider');
    let maxYear = Math.max(...years);
    slider.max = maxYear;
    let filterYear = endYear || slider.value;
    let filteredYears = years.filter(y => y <= filterYear);
    let filteredValues = values.slice(0, filteredYears.length);
    document.getElementById('sliderValue').innerText = filterYear;

    if (chartInstance) chartInstance.destroy();
    const ctx = document.getElementById('trendChart').getContext('2d');
    chartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels: filteredYears,
            datasets: [{
                label: 'Malnutrition (%)',
                data: filteredValues,
                borderColor: '#3b82f6',
                backgroundColor: 'rgba(59,130,246,0.1)',
                tension: 0.3,
                fill: true
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: { legend: { labels: { color: '#ccc' } } },
            scales: {
                y: { grid: { color: 'rgba(255,255,255,0.05)' }, ticks: { color: '#ccc' } },
                x: { ticks: { color: '#ccc' } }
            }
        }
    });
}

// Load feature importance bar chart
async function loadFeatureImportance() {
    const res = await fetch('/api/feature_importance');
    if (!res.ok) return;
    const data = await res.json();
    if (importanceChart) importanceChart.destroy();
    const ctx = document.getElementById('importanceChart').getContext('2d');
    importanceChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: data.names,
            datasets: [{ label: 'Importance', data: data.values, backgroundColor: '#3b82f6', borderRadius: 6 }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: true,
            plugins: { legend: { display: false } },
            scales: { x: { ticks: { color: '#ccc' } }, y: { ticks: { color: '#ccc' } } }
        }
    });
}

// Load model performance metrics
async function loadMetrics() {
    try {
        const res = await fetch('/api/metrics');
        if (!res.ok) throw new Error();
        const metrics = await res.json();
        const container = document.getElementById('metricsDisplay');
        if (!container) return;
        container.innerHTML = `
            <div class="metric-item">
                <div class="metric-value">${(metrics.accuracy * 100).toFixed(1)}%</div>
                <div class="metric-label">Accuracy</div>
            </div>
            <div class="metric-item">
                <div class="metric-value">${(metrics.precision * 100).toFixed(1)}%</div>
                <div class="metric-label">Precision</div>
            </div>
            <div class="metric-item">
                <div class="metric-value">${(metrics.recall * 100).toFixed(1)}%</div>
                <div class="metric-label">Recall</div>
            </div>
            <div class="metric-item">
                <div class="metric-value">${(metrics.f1 * 100).toFixed(1)}%</div>
                <div class="metric-label">F1 Score</div>
            </div>
        `;
    } catch (err) {
        console.warn('Could not load metrics');
        const container = document.getElementById('metricsDisplay');
        if (container) container.innerHTML = '<div class="metric-item">Metrics not available</div>';
    }
}

// Load explanation for a country's last prediction
async function explainPrediction(countryCode) {
    const res = await fetch(`/api/explain/${countryCode}`);
    if (!res.ok) return;
    const data = await res.json();
    let html = `<ul style="margin:0; padding-left:1.2rem;">`;
    if (data.features) {
        data.features.forEach(f => {
            html += `<li><strong>${f.feature}</strong>: ${f.value} (${f.impact} deviation)</li>`;
        });
    }
    html += `</ul><p style="margin-top:0.5rem;">${data.summary || ''}</p>`;
    document.getElementById('explanationPanel').innerHTML = html;
}

// Predict crisis risk for selected country
async function predict() {
    if (!currentCountry) { alert('Select a country first'); return; }
    const res = await fetch(`/predict?country=${currentCountry}`);
    const data = await res.json();
    if (data.error) { alert(data.error); return; }

    document.getElementById('resultCard').classList.remove('hidden');
    document.getElementById('countryNameBadge').innerText = currentCountry;
    const risk = data.risk_level;
    const badge = document.getElementById('riskBadge');
    badge.innerText = risk;
    badge.setAttribute('data-risk', risk);
    const conf = (data.confidence * 100).toFixed(1);
    document.getElementById('confidenceText').innerText = `${conf}%`;
    document.getElementById('confidenceFill').style.width = `${conf}%`;
    document.getElementById('crisisMessage').innerHTML = data.crisis_risk_next_year ? 
        'CRISIS LIKELY next year – immediate action recommended' : 
        'Low risk of crisis next year – continue monitoring';
    await loadHistory(currentCountry);
    await explainPrediction(currentCountry);
}

// Export dashboard as PDF
async function exportReport() {
    const element = document.querySelector('.main-dashboard');
    html2canvas(element, { scale: 2 }).then(canvas => {
        const img = canvas.toDataURL('image/png');
        const { jsPDF } = window.jspdf;
        const pdf = new jsPDF('landscape');
        pdf.addImage(img, 'PNG', 10, 10, 280, 150);
        pdf.save(`databridge_${currentCountry}.pdf`);
    });
}

// Dark/light theme toggle
document.getElementById('themeToggle').addEventListener('change', (e) => {
    document.body.classList.toggle('dark', e.target.checked);
});

// Event listeners
document.getElementById('predictBtn').onclick = predict;
document.getElementById('exportBtn').onclick = exportReport;
document.getElementById('yearSlider').oninput = (e) => {
    if (currentCountry) loadHistory(currentCountry, parseInt(e.target.value));
};

// Initialize everything
initMap();
setupDropdown();
loadCountries();
loadFeatureImportance();
loadMetrics();

// Initialize 3D globe
(async () => {
    await new Promise(r => setTimeout(r, 200));
    const module = await import('/static/globe.js');
    if (module && module.initGlobe) module.initGlobe();
})();