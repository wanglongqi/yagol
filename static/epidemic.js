const canvas = document.getElementById('gridCanvas');
const ctx = canvas.getContext('2d');
const chartCanvas = document.getElementById('seirChart');

const COLORS = {
    0: '#3498db',
    1: '#f1c40f',
    2: '#e74c3c',
    3: '#2ecc71'
};

let currentCellSize = 8;
let simulation = null;
let playing = false;
let playInterval = null;
let chart = null;
let historyData = { susceptible: [], exposed: [], infected: [], recovered: [], days: [] };
let stepTimes = [];

function resizeCanvas() {
    if (!simulation) return;
    
    const wrapper = canvas.parentElement;
    const canvasW = wrapper.clientWidth;
    const canvasH = canvasW * (simulation.height / simulation.width);
    
    canvas.width = canvasW;
    canvas.height = canvasH;
    canvas.style.width = canvasW + 'px';
    canvas.style.height = canvasH + 'px';
}

function initChart() {
    if (chart) chart.destroy();
    chart = new Chart(chartCanvas, {
        type: 'line',
        data: {
            labels: historyData.days,
            datasets: [
                { label: 'Susceptible', data: historyData.susceptible, borderColor: '#3498db', fill: false, tension: 0.1 },
                { label: 'Exposed', data: historyData.exposed, borderColor: '#f1c40f', fill: false, tension: 0.1 },
                { label: 'Infected', data: historyData.infected, borderColor: '#e74c3c', fill: false, tension: 0.1 },
                { label: 'Recovered', data: historyData.recovered, borderColor: '#2ecc71', fill: false, tension: 0.1 }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: { 
                y: { beginAtZero: true },
                x: { title: { display: true, text: 'Day' } }
            },
            plugins: {
                legend: { position: 'top' }
            }
        }
    });
}

function render() {
    if (!simulation) return;
    
    resizeCanvas();
    currentCellSize = canvas.width / simulation.width;
    
    ctx.fillStyle = '#1a1a2e';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    
    for (let y = 0; y < simulation.height; y++) {
        for (let x = 0; x < simulation.width; x++) {
            ctx.fillStyle = COLORS[simulation.cells[y][x]];
            ctx.fillRect(
                x * currentCellSize,
                y * currentCellSize,
                currentCellSize - 1,
                currentCellSize - 1
            );
        }
    }
}

function updateStats(data) {
    document.getElementById('day').textContent = data.day;
    document.getElementById('susceptible').textContent = data.stats.susceptible;
    document.getElementById('exposed').textContent = data.stats.exposed;
    document.getElementById('infected').textContent = data.stats.infected;
    document.getElementById('recovered').textContent = data.stats.recovered;
    
    if (data.r0 !== undefined) {
        document.getElementById('r0').textContent = data.r0.toFixed(2);
    }
    
    if (data.step_time_ms !== undefined) {
        stepTimes.push(data.step_time_ms);
        document.getElementById('stepTime').textContent = data.step_time_ms.toFixed(3);
    }
    
    historyData.days.push(data.day);
    historyData.susceptible.push(data.stats.susceptible);
    historyData.exposed.push(data.stats.exposed);
    historyData.infected.push(data.stats.infected);
    historyData.recovered.push(data.stats.recovered);
    
    if (chart) chart.update('none');
}

async function startSimulation() {
    const width = document.getElementById('gridWidth').value;
    const height = document.getElementById('gridHeight').value;
    const infectionRate = document.getElementById('infectionRate').value;
    const incubationDays = document.getElementById('incubationDays').value;
    const recoveryDays = document.getElementById('recoveryDays').value;
    const algorithm = document.getElementById('algorithmSelect').value;
    
    const response = await fetch(`/api/epidemic/start?width=${width}&height=${height}&infection_rate=${infectionRate}&incubation_days=${incubationDays}&recovery_days=${recoveryDays}&initial_infected=5&algorithm=${algorithm}`, { method: 'POST' });
    simulation = await response.json();
    
    historyData = { susceptible: [], exposed: [], infected: [], recovered: [], days: [] };
    stepTimes = [];
    initChart();
    render();
    updateStats(simulation);
}

async function stepSimulation() {
    const startTime = performance.now();
    const response = await fetch('/api/epidemic/step', { method: 'POST' });
    const endTime = performance.now();
    const clientTime = endTime - startTime;
    
    const data = await response.json();
    if (data.error) {
        console.error(data.error);
        return;
    }
    simulation = data;
    
    if (!data.step_time_ms) {
        data.step_time_ms = clientTime;
    }
    
    render();
    updateStats(simulation);
    
    if (data.ended) {
        playing = false;
        document.getElementById('playBtn').textContent = 'Play';
        if (playInterval) clearInterval(playInterval);
        showReport(data.report);
    }
}

function showReport(report) {
    const modal = document.getElementById('reportModal');
    const content = document.getElementById('reportContent');
    
    content.innerHTML = `
        <h3>仿真结束报告</h3>
        <div class="report-grid">
            <div class="report-item">
                <span class="report-label">总天数</span>
                <span class="report-value">${report.total_days}</span>
            </div>
            <div class="report-item">
                <span class="report-label">总人口</span>
                <span class="report-value">${report.total_population}</span>
            </div>
            <div class="report-item">
                <span class="report-label">感染率</span>
                <span class="report-value highlight">${report.infection_rate}%</span>
            </div>
            <div class="report-item">
                <span class="report-label">峰值感染人数</span>
                <span class="report-value">${report.peak_infected}</span>
            </div>
            <div class="report-item">
                <span class="report-label">峰值潜伏人数</span>
                <span class="report-value">${report.peak_exposed}</span>
            </div>
            <div class="report-item">
                <span class="report-label">峰值感染日</span>
                <span class="report-value">Day ${report.peak_infected_day}</span>
            </div>
            <div class="report-item">
                <span class="report-label">最终易感</span>
                <span class="report-value stat-s">${report.final_susceptible}</span>
            </div>
            <div class="report-item">
                <span class="report-label">最终康复</span>
                <span class="report-value stat-r">${report.final_recovered}</span>
            </div>
        </div>
    `;
    
    modal.style.display = 'flex';
}

async function resetSimulation() {
    playing = false;
    document.getElementById('playBtn').textContent = 'Play';
    if (playInterval) clearInterval(playInterval);
    
    const response = await fetch('/api/epidemic/reset', { method: 'POST' });
    const data = await response.json();
    if (data.error) {
        await startSimulation();
        return;
    }
    simulation = data;
    
    historyData = { susceptible: [], exposed: [], infected: [], recovered: [], days: [] };
    stepTimes = [];
    initChart();
    render();
    updateStats(simulation);
}

async function vaccinate() {
    const coverage = document.getElementById('vaccination').value / 100;
    const response = await fetch(`/api/epidemic/vaccinate?coverage=${coverage}`, { method: 'POST' });
    const data = await response.json();
    if (!data.error) {
        simulation = data;
        render();
    }
}

async function testPopulation() {
    const rate = document.getElementById('testing').value / 100;
    const response = await fetch(`/api/epidemic/test?detection_rate=${rate}`, { method: 'POST' });
    const data = await response.json();
    if (!data.error) {
        simulation = data;
        render();
    }
}

async function setSocialDistance() {
    const neighbors = document.getElementById('socialDistance').value;
    await fetch(`/api/epidemic/social_distance?max_neighbors=${neighbors}`, { method: 'POST' });
    document.getElementById('socialDistValue').textContent = neighbors;
}

document.getElementById('startBtn').addEventListener('click', startSimulation);
document.getElementById('stepBtn').addEventListener('click', stepSimulation);
document.getElementById('resetBtn').addEventListener('click', resetSimulation);
document.getElementById('vaccinateBtn').addEventListener('click', vaccinate);
document.getElementById('testBtn').addEventListener('click', testPopulation);

document.getElementById('socialDistance').addEventListener('input', (e) => {
    document.getElementById('socialDistValue').textContent = e.target.value;
    setSocialDistance();
});

document.getElementById('infectionRate').addEventListener('input', (e) => {
    document.getElementById('infectionRateValue').textContent = e.target.value;
});
document.getElementById('incubationDays').addEventListener('input', (e) => {
    document.getElementById('incubationValue').textContent = e.target.value;
});
document.getElementById('recoveryDays').addEventListener('input', (e) => {
    document.getElementById('recoveryValue').textContent = e.target.value;
});
document.getElementById('vaccination').addEventListener('input', (e) => {
    document.getElementById('vaccValue').textContent = e.target.value;
});
document.getElementById('testing').addEventListener('input', (e) => {
    document.getElementById('testValue').textContent = e.target.value;
});

document.getElementById('playBtn').addEventListener('click', () => {
    playing = !playing;
    document.getElementById('playBtn').textContent = playing ? 'Pause' : 'Play';
    if (playing) {
        playInterval = setInterval(stepSimulation, 100);
    } else {
        clearInterval(playInterval);
    }
});

canvas.addEventListener('click', async (e) => {
    if (!simulation) return;
    const x = Math.floor(e.offsetX / currentCellSize);
    const y = Math.floor(e.offsetY / currentCellSize);
    if (x >= 0 && x < simulation.width && y >= 0 && y < simulation.height) {
        simulation.cells[y][x] = 2;
        render();
    }
});

window.addEventListener('resize', () => {
    if (simulation) render();
});

document.getElementById('algorithmSelect').addEventListener('change', () => {
    if (simulation) {
        startSimulation();
    }
});

startSimulation();
