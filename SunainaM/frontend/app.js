const API_BASE_URL = 'http://localhost:5000/api';

// State
let map = null;
let heatLayer = null;
let markers = [];
let trendChart = null;
let currentTempContext = 32.0;
let forecastTempContext = 32.0;
let forecastYearContext = 2030;
let areaContext = "";

// DOM Elements
const areaSelect = document.getElementById('areaSelect');
const yearSlider = document.getElementById('yearSlider');
const yearVal = document.getElementById('yearVal');
const runAnalysisBtn = document.getElementById('runAnalysisBtn');
const resultsContainer = document.getElementById('resultsContainer');
const loadingOverlay = document.getElementById('loadingOverlay');

const valCurrTemp = document.getElementById('valCurrTemp');
const valFcastTemp = document.getElementById('valFcastTemp');
const valNdbi = document.getElementById('valNdbi');
const lblFcastYear = document.getElementById('lblFcastYear');
const suggestionsList = document.getElementById('suggestionsList');

// Chatbot Elements
const chatToggle = document.getElementById('chatToggle');
const chatWindow = document.getElementById('chatWindow');
const chatClose = document.getElementById('chatClose');
const chatInput = document.getElementById('chatInput');
const chatSend = document.getElementById('chatSend');
const chatBody = document.getElementById('chatBody');

// Auth Elements
const authOverlay = document.getElementById('authOverlay');
const mainAppContainer = document.getElementById('mainAppContainer');
const loginForm = document.getElementById('loginForm');
const signupForm = document.getElementById('signupForm');
const linkToSignup = document.getElementById('linkToSignup');
const linkToLogin = document.getElementById('linkToLogin');
const authTitle = document.getElementById('authTitle');
const authError = document.getElementById('authError');

const btnLogin = document.getElementById('btnLogin');
const loginUser = document.getElementById('loginUser');
const loginPass = document.getElementById('loginPass');

const btnSignup = document.getElementById('btnSignup');
const regUser = document.getElementById('regUser');
const regEmail = document.getElementById('regEmail');
const regPhone = document.getElementById('regPhone');
const regPass = document.getElementById('regPass');

const displayUsername = document.getElementById('displayUsername');
const btnLogout = document.getElementById('btnLogout');

// Initialization
document.addEventListener('DOMContentLoaded', () => {
    fetchAreas();
    
    yearSlider.addEventListener('input', (e) => {
        yearVal.textContent = e.target.value;
    });

    runAnalysisBtn.addEventListener('click', runAnalysis);
    
    // Chatbot listeners
    chatToggle.addEventListener('click', () => chatWindow.classList.remove('hidden'));
    chatClose.addEventListener('click', () => chatWindow.classList.add('hidden'));
    chatSend.addEventListener('click', sendMessage);
    chatInput.addEventListener('keypress', (e) => {
        if(e.key === 'Enter') sendMessage();
    });

    // Auth listeners
    linkToSignup.addEventListener('click', (e) => {
        e.preventDefault();
        loginForm.classList.add('hidden');
        signupForm.classList.remove('hidden');
        authTitle.textContent = 'Create an Account';
        authError.classList.add('hidden');
    });

    linkToLogin.addEventListener('click', (e) => {
        e.preventDefault();
        signupForm.classList.add('hidden');
        loginForm.classList.remove('hidden');
        authTitle.textContent = 'Welcome Back';
        authError.classList.add('hidden');
    });

    btnLogin.addEventListener('click', doLogin);
    btnSignup.addEventListener('click', doSignup);
    btnLogout.addEventListener('click', doLogout);
});

function showError(msg) {
    authError.textContent = msg;
    authError.classList.remove('hidden');
}

async function doLogin() {
    const username = loginUser.value.trim();
    const password = loginPass.value.trim();
    
    if(!username || !password) {
        showError("Please enter both username and password.");
        return;
    }
    
    try {
        const resp = await fetch(`${API_BASE_URL}/login`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({username, password})
        });
        
        const data = await resp.json();
        if(resp.ok && data.success) {
            authOverlay.classList.add('hidden');
            mainAppContainer.classList.remove('hidden');
            displayUsername.textContent = username;
            loginPass.value = '';
            
            // Re-render map inside the now-visible container
            if (map) {
                setTimeout(() => map.invalidateSize(), 300);
            }
        } else {
            showError(data.message || "Invalid credentials.");
        }
    } catch(err) {
        showError("Error connecting to server. Is Flask running?");
    }
}

async function doSignup() {
    const username = regUser.value.trim();
    const email = regEmail.value.trim();
    const phone = regPhone.value.trim();
    const password = regPass.value.trim();
    
    if(!username || !email || !phone || !password) {
        showError("All fields are required.");
        return;
    }
    
    try {
        const resp = await fetch(`${API_BASE_URL}/signup`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({username, email, phone, password})
        });
        
        const data = await resp.json();
        if(resp.ok && data.success) {
            alert("Signup successful! Please log in.");
            linkToLogin.click();
            regPass.value = '';
        } else {
            showError(data.message || "Signup failed.");
        }
    } catch(err) {
        showError("Error connecting to server.");
    }
}

function doLogout() {
    mainAppContainer.classList.add('hidden');
    authOverlay.classList.remove('hidden');
    loginUser.value = '';
    loginPass.value = '';
    authError.classList.add('hidden');
}

async function fetchAreas() {
    try {
        const response = await fetch(`${API_BASE_URL}/areas`);
        const data = await response.json();
        
        areaSelect.innerHTML = '<option value="">-- Select Area in Bengaluru --</option>';
        data.areas.forEach(area => {
            const option = document.createElement('option');
            option.value = area.name;
            option.textContent = area.name;
            // Store lat/lon for API if needed, though backend accepts name
            option.dataset.lat = area.lat;
            option.dataset.lon = area.lon;
            areaSelect.appendChild(option);
        });
    } catch (error) {
        console.error("Failed to fetch areas", error);
        areaSelect.innerHTML = '<option value="">Error loading areas (Backend offline?)</option>';
    }
}

async function runAnalysis() {
    const areaName = areaSelect.value;
    const year = yearSlider.value;
    
    if(!areaName) {
        alert("Please select an area first.");
        return;
    }
    
    const selectedOption = areaSelect.options[areaSelect.selectedIndex];
    const lat = selectedOption.dataset.lat;
    const lon = selectedOption.dataset.lon;

    // Show loading
    loadingOverlay.classList.remove('hidden');
    resultsContainer.classList.add('hidden');
    
    try {
        const response = await fetch(`${API_BASE_URL}/predict?area=${encodeURIComponent(areaName)}&year=${year}&lat=${lat}&lon=${lon}`);
        if(!response.ok) throw new Error("Server Error");
        
        const data = await response.json();
        updateDashboard(data);
    } catch(error) {
        console.error(error);
        alert("Error running analysis. Is the Flask backend running?");
    } finally {
        loadingOverlay.classList.add('hidden');
    }
}

function updateDashboard(data) {
    const curr = data.current_metrics;
    const fcast = data.forecast_metrics;
    
    currentTempContext = curr.temperature;
    forecastTempContext = fcast.temperature;
    forecastYearContext = fcast.year;
    areaContext = data.area;

    // Update Metrics
    valCurrTemp.textContent = `${curr.temperature.toFixed(1)}°C`;
    valFcastTemp.textContent = `${fcast.temperature.toFixed(1)}°C`;
    valNdbi.textContent = fcast.ndbi;
    lblFcastYear.textContent = fcast.year;
    
    // Determine status coloring
    const isHot = fcast.status === 'red_hot';
    valFcastTemp.style.color = isHot ? 'var(--danger)' : 'var(--success)';
    
    // Suggestions
    suggestionsList.innerHTML = '';
    fcast.suggestions.forEach(sug => {
        const li = document.createElement('li');
        // Simple markdown bold replacement
        li.innerHTML = sug.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
        li.style.cursor = 'pointer';
        li.title = 'Click to view on map';
        
        li.addEventListener('click', () => {
            if (!map || !data.actionable_zones) return;
            const text = sug.toLowerCase();
            let targetType = null;
            if (text.includes('tree')) targetType = 'tree';
            else if (text.includes('roof')) targetType = 'greenroof';
            else if (text.includes('pavement')) targetType = 'pavement';
            
            if (targetType) {
                const zone = data.actionable_zones.find(z => z.type === targetType);
                if (zone) {
                    map.setView([zone.lat, zone.lon], 18, {animate: true});
                    const targetMarker = markers.find(m => m.getLatLng().lat === zone.lat && m.getLatLng().lng === zone.lon);
                    if (targetMarker) targetMarker.openPopup();
                }
            }
        });
        suggestionsList.appendChild(li);
    });
    
    // Show Container
    resultsContainer.classList.remove('hidden');
    
    // Initialize/Update Visuals
    setTimeout(() => {
        updateMap(data);
        updateChart(data);
    }, 100);
}

function updateMap(data) {
    if(!map) {
        map = L.map('map').setView([data.lat, data.lon], 15);
        
        // High detail OpenStreetMap tiles showing roads & buildings
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            maxZoom: 19,
            attribution: '© OpenStreetMap contributors'
        }).addTo(map);
    } else {
        map.setView([data.lat, data.lon], 15);
        // Clear old layers
        if(heatLayer) map.removeLayer(heatLayer);
        markers.forEach(m => map.removeLayer(m));
        markers = [];
    }

    // Add Central Marker
    const mainMarker = L.marker([data.lat, data.lon]).addTo(map)
        .bindPopup(`<b>${data.area}</b><br>Target Analysis Zone`).openPopup();
    markers.push(mainMarker);

    // Add Thermal Heatmap overlay (using Red)
    if(data.heatmap_points && data.heatmap_points.length > 0) {
        const heatData = data.heatmap_points.map(p => [p[0], p[1], p[2]]);
        heatLayer = L.heatLayer(heatData, {
            radius: 35,
            blur: 25,
            maxZoom: 15,
            gradient: {0.4: 'yellow', 0.6: 'orange', 1.0: 'red'}
        }).addTo(map);
    }

    // Add Actionable Mitigation Zones
    data.actionable_zones.forEach(zone => {
        let iconColor = 'gray';
        let iconHtml = '<i class="bx bx-map"></i>';
        
        if(zone.type === 'tree') { iconColor = 'green'; iconHtml = '<i class="bx bx-leaf" style="color:white; font-size:16px;"></i>'; }
        if(zone.type === 'greenroof') { iconColor = 'purple'; iconHtml = '<i class="bx bx-home" style="color:white; font-size:16px;"></i>'; }
        if(zone.type === 'pavement') { iconColor = '#555'; iconHtml = '<i class="bx bx-road" style="color:white; font-size:16px;"></i>'; }

        const customIcon = L.divIcon({
            className: 'custom-div-icon',
            html: `<div style="background-color:${iconColor}; width:24px; height:24px; border-radius:50%; display:flex; align-items:center; justify-content:center; border:2px solid white; box-shadow:0 2px 5px rgba(0,0,0,0.5);">${iconHtml}</div>`,
            iconSize: [30, 42],
            iconAnchor: [15, 42]
        });

        const m = L.marker([zone.lat, zone.lon], {icon: customIcon}).addTo(map)
            .bindPopup(`<b>Suggested Action:</b><br>${zone.desc}`);
        
        m.on('click', function() {
            map.setView([zone.lat, zone.lon], 18, {animate: true});
        });
        
        markers.push(m);
    });
    
    // Invalidate size to fix rendering issues inside hidden flex containers
    setTimeout(() => map.invalidateSize(), 300);
}

function updateChart(data) {
    const ctx = document.getElementById('trendChart').getContext('2d');
    
    if(trendChart) {
        trendChart.destroy();
    }
    
    const labels = [];
    const temps = [];
    
    if(data.history && data.history.length > 0) {
        data.history.forEach(h => {
            labels.push(h.year);
            temps.push(h.lst);
        });
    } else {
        // Fallback fake history if none exists
        let yr = data.current_metrics.year - 5;
        let t = data.current_metrics.temperature - 1.5;
        for(let i=0; i<5; i++) {
            labels.push(yr + i);
            temps.push(t + (i*0.3));
        }
    }
    
    // Add current and forecast
    labels.push(data.current_metrics.year);
    temps.push(data.current_metrics.temperature);
    
    labels.push(data.forecast_metrics.year);
    temps.push(data.forecast_metrics.temperature);
    
    trendChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Surface Temperature (°C)',
                data: temps,
                borderColor: '#ff6b35',
                backgroundColor: 'rgba(255, 107, 53, 0.1)',
                borderWidth: 3,
                pointBackgroundColor: ['#fff', '#fff', '#fff', '#fff', '#fff', '#3b82f6', '#ef4444'],
                pointBorderColor: '#ff6b35',
                pointRadius: 5,
                pointHoverRadius: 8,
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    labels: { color: '#e5e7eb' }
                }
            },
            scales: {
                y: {
                    grid: { color: 'rgba(255,255,255,0.05)' },
                    ticks: { color: '#9ca3af' }
                },
                x: {
                    grid: { color: 'rgba(255,255,255,0.05)' },
                    ticks: { color: '#9ca3af' }
                }
            }
        }
    });
}

// Chatbot Logic
async function sendMessage() {
    const msg = chatInput.value.trim();
    if(!msg) return;
    
    appendMessage(msg, 'user-message');
    chatInput.value = '';
    
    // Simulate thinking
    const typingDiv = appendMessage('...', 'bot-message');
    
    try {
        const response = await fetch(`${API_BASE_URL}/chat`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                message: msg,
                current_temp: currentTempContext,
                forecast_temp: forecastTempContext,
                forecast_year: forecastYearContext,
                area: areaContext
            })
        });
        
        const data = await response.json();
        
        // Remove typing indicator
        typingDiv.remove();
        
        appendMessage(data.reply, 'bot-message');
        
        // Optionally update the context temperature if we want chained logic
        // currentTempContext = data.new_temp;
        
    } catch(err) {
        typingDiv.remove();
        appendMessage('Sorry, I am having trouble connecting to the analytics engine.', 'bot-message');
    }
}

function appendMessage(text, className) {
    const div = document.createElement('div');
    div.className = `message ${className}`;
    div.textContent = text;
    chatBody.appendChild(div);
    chatBody.scrollTop = chatBody.scrollHeight;
    return div;
}
