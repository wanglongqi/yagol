const canvas = document.getElementById('gridCanvas');
const ctx = canvas.getContext('2d');

let CELL_SIZE = 10;
const COLOR_ALIVE = '#64c864';
const COLOR_DEAD = '#141428';
const COLOR_GRID = '#1e3a5f';

let gridState = null;
let ws = null;
let playing = false;
let algorithmTimes = {};

function resizeCanvas() {
    if (!gridState) return;
    
    const wrapper = canvas.parentElement;
    const canvasW = wrapper.clientWidth;
    const canvasH = canvasW * (gridState.height / gridState.width);
    
    canvas.width = canvasW;
    canvas.height = canvasH;
    canvas.style.width = canvasW + 'px';
    canvas.style.height = canvasH + 'px';
}

function calculateCellSize() {
    if (!gridState) return 10;
    return canvas.width / gridState.width;
}

function connectWebSocket() {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    ws = new WebSocket(`${protocol}//${window.location.host}/ws`);
    
    ws.onopen = () => {
        console.log('Connected to WebSocket');
    };
    
    ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        gridState = data;
        render();
        updateUI(data);
    };
    
    ws.onerror = (error) => {
        console.error('WebSocket error:', error);
    };
    
    ws.onclose = () => {
        console.log('WebSocket disconnected, reconnecting...');
        setTimeout(connectWebSocket, 1000);
    };
}

function send(type, data = {}) {
    if (ws && ws.readyState === WebSocket.OPEN) {
        ws.send(JSON.stringify({ type, ...data }));
    }
}

function render() {
    if (!gridState) return;
    
    resizeCanvas();
    CELL_SIZE = calculateCellSize();
    
    ctx.fillStyle = COLOR_DEAD;
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    
    ctx.fillStyle = COLOR_ALIVE;
    for (let y = 0; y < gridState.height; y++) {
        for (let x = 0; x < gridState.width; x++) {
            if (gridState.cells[y][x]) {
                ctx.fillRect(
                    x * CELL_SIZE + 1,
                    y * CELL_SIZE + 1,
                    CELL_SIZE - 2,
                    CELL_SIZE - 2
                );
            }
        }
    }
    
    ctx.strokeStyle = COLOR_GRID;
    ctx.lineWidth = 0.5;
    for (let x = 0; x <= gridState.width; x++) {
        ctx.beginPath();
        ctx.moveTo(x * CELL_SIZE, 0);
        ctx.lineTo(x * CELL_SIZE, canvas.height);
        ctx.stroke();
    }
    for (let y = 0; y <= gridState.height; y++) {
        ctx.beginPath();
        ctx.moveTo(0, y * CELL_SIZE);
        ctx.lineTo(canvas.width, y * CELL_SIZE);
        ctx.stroke();
    }
}

function updateUI(data) {
    document.getElementById('generation').textContent = data.generation;
    document.getElementById('currentAlgo').textContent = data.algorithm;
    
    if (data.time_ms !== undefined) {
        document.getElementById('timeMs').textContent = data.time_ms.toFixed(2);
        
        algorithmTimes[data.algorithm] = data.time_ms;
        updateSpeedPanel();
    }
}

function updateSpeedPanel() {
    const container = document.getElementById('speedResults');
    container.innerHTML = '';
    
    const sorted = Object.entries(algorithmTimes).sort((a, b) => a[1] - b[1]);
    
    for (const [name, time] of sorted) {
        const div = document.createElement('div');
        div.className = 'speed-item';
        if (time < 10) div.classList.add('fast');
        else if (time < 50) div.classList.add('medium');
        else div.classList.add('slow');
        div.textContent = `${name}: ${time.toFixed(2)}ms`;
        container.appendChild(div);
    }
}

function getGridCell(event) {
    if (!gridState) return { x: -1, y: -1 };
    const x = Math.floor(event.offsetX / CELL_SIZE);
    const y = Math.floor(event.offsetY / CELL_SIZE);
    return { x, y };
}

canvas.addEventListener('click', (e) => {
    const { x, y } = getGridCell(e);
    send('toggle_cell', { x, y });
});

let isDrawing = false;
canvas.addEventListener('mousedown', (e) => {
    if (e.button === 0) {
        isDrawing = true;
        const { x, y } = getGridCell(e);
        send('toggle_cell', { x, y });
    }
});

canvas.addEventListener('mousemove', (e) => {
    if (isDrawing) {
        const { x, y } = getGridCell(e);
        if (gridState && gridState.cells[y] && gridState.cells[y][x] === 0) {
            send('toggle_cell', { x, y });
        }
    }
});

canvas.addEventListener('mouseup', () => {
    isDrawing = false;
});

canvas.addEventListener('mouseleave', () => {
    isDrawing = false;
});

window.addEventListener('resize', () => {
    if (gridState) {
        render();
    }
});

document.getElementById('playBtn').addEventListener('click', () => {
    playing = !playing;
    send('toggle_play');
    document.getElementById('playBtn').textContent = playing ? 'Pause' : 'Play';
});

document.getElementById('stepBtn').addEventListener('click', () => {
    send('step');
});

document.getElementById('clearBtn').addEventListener('click', () => {
    playing = false;
    document.getElementById('playBtn').textContent = 'Play';
    send('clear');
});

document.getElementById('randomBtn').addEventListener('click', () => {
    playing = false;
    document.getElementById('playBtn').textContent = 'Play';
    send('randomize');
});

document.getElementById('speedSlider').addEventListener('input', (e) => {
    const speed = parseInt(e.target.value);
    document.getElementById('speedValue').textContent = speed;
    send('set_speed', { speed });
});

document.getElementById('algorithmSelect').addEventListener('change', (e) => {
    send('set_algorithm', { name: e.target.value });
    fetchVisualization(e.target.value);
});

document.getElementById('ruleInput').addEventListener('change', (e) => {
    send('set_rules', { rule_str: e.target.value });
});

document.getElementById('resizeBtn').addEventListener('click', () => {
    const width = parseInt(document.getElementById('widthInput').value);
    const height = parseInt(document.getElementById('heightInput').value);
    playing = false;
    document.getElementById('playBtn').textContent = 'Play';
    send('set_size', { width, height });
});

async function fetchVisualization(algoName) {
    try {
        const response = await fetch('/api/visualization');
        const viz = await response.json();
        
        document.getElementById('vizTitle').textContent = viz.title || '';
        document.getElementById('vizDesc').textContent = viz.description || '';
        document.getElementById('vizCode').textContent = viz.code || '';
        document.getElementById('vizComplexity').textContent = viz.complexity ? `复杂度: ${viz.complexity}` : '';
    } catch (e) {
        console.error('Failed to fetch visualization:', e);
    }
}

connectWebSocket();
fetchVisualization('Python Loop');
