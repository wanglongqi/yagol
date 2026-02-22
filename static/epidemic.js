const canvas = document.getElementById('gridCanvas');
const ctx = canvas.getContext('2d');
const chartCanvas = document.getElementById('seirChart');

const CELL_SIZE = 8;
const COLORS = {
    0: '#3498db',
    1: '#f1c40f',
    2: '#e74c3c',
    3: '#2ecc71'
};

const STATE_NAMES = ['Susceptible', 'Exposed', 'Infected', 'Recovered'];

let simulation = null;
let playing = false;
let playInterval = null;
let chart = null;
let historyData = { susceptible: [], exposed: [], infected: [], recovered: [], days: [] };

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
    
    const width = simulation.width * CELL_SIZE;
    const height = simulation.height * CELL_SIZE;
    
    canvas.width = width;
    canvas.height = height;
    
    for (let y = 0; y < simulation.height; y++) {
        for (let x = 0; x < simulation.width; x++) {
            ctx.fillStyle = COLORS[simulation.cells[y][x]];
            ctx.fillRect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE - 1, CELL_SIZE - 1);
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
    
    historyData.days.push(data.day);
    historyData.susceptible.push(data.stats.susceptible);
    historyData.exposed.push(data.stats.exposed);
    historyData.infected.push(data.stats.infected);
    historyData.recovered.push(data.stats.recovered);
    
    if (chart) chart.update('none');
}

async function startSimulation() {
    const infectionRate = document.getElementById('infectionRate').value;
    const incubationDays = document.getElementById('incubationDays').value;
    const recoveryDays = document.getElementById('recoveryDays').value;
    
    const response = await fetch(`/api/epidemic/start?width=60&height=50&infection_rate=${infectionRate}&incubation_days=${incubationDays}&recovery_days=${recoveryDays}&initial_infected=5`, { method: 'POST' });
    simulation = await response.json();
    
    historyData = { susceptible: [], exposed: [], infected: [], recovered: [], days: [] };
    initChart();
    render();
    updateStats(simulation);
}

async function stepSimulation() {
    const response = await fetch('/api/epidemic/step', { method: 'POST' });
    const data = await response.json();
    if (data.error) {
        console.error(data.error);
        return;
    }
    simulation = data;
    render();
    updateStats(simulation);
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
        playInterval = setInterval(stepSimulation, 200);
    } else {
        clearInterval(playInterval);
    }
});

canvas.addEventListener('click', async (e) => {
    if (!simulation) return;
    const rect = canvas.getBoundingClientRect();
    const x = Math.floor((e.clientX - rect.left) / CELL_SIZE);
    const y = Math.floor((e.clientY - rect.top) / CELL_SIZE);
    if (x >= 0 && x < simulation.width && y >= 0 && y < simulation.height) {
        simulation.cells[y][x] = 2;
        render();
    }
});

startSimulation();
