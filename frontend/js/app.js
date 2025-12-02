/**
 * Energy Consumption Forecasting Dashboard
 * Main JavaScript Application
 */

// Global Data Store
let appData = {
    dataset: null,
    predictions: null,
    metrics: null
};

// Plotly Theme Configuration
const plotlyLayout = {
    paper_bgcolor: 'rgba(0,0,0,0)',
    plot_bgcolor: 'rgba(0,0,0,0)',
    font: { color: '#e0e0e0', family: 'Inter' },
    margin: { t: 50, r: 30, b: 50, l: 60 },
    xaxis: {
        gridcolor: 'rgba(200, 232, 75, 0.1)',
        linecolor: 'rgba(200, 232, 75, 0.2)',
        zerolinecolor: 'rgba(200, 232, 75, 0.1)'
    },
    yaxis: {
        gridcolor: 'rgba(200, 232, 75, 0.1)',
        linecolor: 'rgba(200, 232, 75, 0.2)',
        zerolinecolor: 'rgba(200, 232, 75, 0.1)'
    }
};

const plotlyConfig = {
    responsive: true,
    displayModeBar: false
};

// Initialize Application
document.addEventListener('DOMContentLoaded', () => {
    initNavigation();
    initHeaderScroll();
    loadAllData();
    initControls();
});

// Navigation System
function initNavigation() {
    const navLinks = document.querySelectorAll('.nav-link');
    
    navLinks.forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const pageName = link.dataset.page;
            navigateTo(pageName);
        });
    });
}

// Navigate to page
function navigateTo(pageName) {
    // Update active nav link
    document.querySelectorAll('.nav-link').forEach(link => {
        link.classList.remove('active');
        if (link.dataset.page === pageName) {
            link.classList.add('active');
        }
    });
    
    // Show corresponding page
    document.querySelectorAll('.page').forEach(page => page.classList.remove('active'));
    document.getElementById(`${pageName}-page`).classList.add('active');
    
    // Scroll to top
    window.scrollTo({ top: 0, behavior: 'smooth' });
    
    // Trigger page-specific rendering with longer delay to ensure DOM is ready
    if (pageName === 'analytics' && appData.dataset) {
        setTimeout(() => {
            renderAnalyticsCharts();
            // Trigger resize to ensure Plotly charts resize properly
            window.dispatchEvent(new Event('resize'));
        }, 200);
    } else if (pageName === 'data-explorer' && appData.dataset) {
        renderDataExplorer();
    } else if (pageName === 'model-evaluation' && appData.metrics) {
        setTimeout(() => {
            renderModelEvaluation();
            window.dispatchEvent(new Event('resize'));
        }, 200);
    }
}

// Header scroll effect
function initHeaderScroll() {
    const header = document.querySelector('.header');
    
    window.addEventListener('scroll', () => {
        if (window.scrollY > 50) {
            header.classList.add('scrolled');
        } else {
            header.classList.remove('scrolled');
        }
    });
}

// Initialize Controls
function initControls() {
    const rowsSlider = document.getElementById('rows-slider');
    const rowsValue = document.getElementById('rows-value');
    
    if (rowsSlider) {
        rowsSlider.addEventListener('input', (e) => {
            rowsValue.textContent = e.target.value;
            if (appData.dataset) {
                renderDataTable();
            }
        });
    }
    
    const sortColumn = document.getElementById('sort-column');
    if (sortColumn) {
        sortColumn.addEventListener('change', () => {
            if (appData.dataset) {
                renderDataTable();
            }
        });
    }
    
    const buildingFilter = document.getElementById('building-filter');
    if (buildingFilter) {
        buildingFilter.addEventListener('change', () => {
            if (appData.dataset) {
                renderAnalyticsCharts();
            }
        });
    }
    
    const chartType = document.getElementById('chart-type');
    if (chartType) {
        chartType.addEventListener('change', () => {
            if (appData.dataset) {
                renderMainChart();
            }
        });
    }
    
    const timeRange = document.getElementById('time-range');
    if (timeRange) {
        timeRange.addEventListener('change', () => {
            if (appData.dataset) {
                renderAnalyticsCharts();
            }
        });
    }
}

// Load All Data
async function loadAllData() {
    try {
        await loadDataset();
        await loadPredictions();
        await loadMetrics();
    } catch (error) {
        console.error('Error loading data:', error);
    }
}

// Get base path for data files
function getBasePath() {
    const path = window.location.pathname;
    if (path.includes('/frontend/')) {
        return '../';
    }
    return '';
}

// Load Dataset
async function loadDataset() {
    const basePath = getBasePath();
    const paths = [
        `${basePath}data/energy_consumption.csv`,
        '../data/energy_consumption.csv',
        'data/energy_consumption.csv'
    ];
    
    for (const path of paths) {
        try {
            const response = await fetch(path);
            if (!response.ok) continue;
            
            const csvText = await response.text();
            if (csvText.includes('<!DOCTYPE') || csvText.trim() === '') continue;
            
            appData.dataset = parseCSV(csvText);
            updateDataStatus('success', `${appData.dataset.length.toLocaleString()} records loaded`);
            renderHomeMetrics();
            populateFilters();
            return;
            
        } catch (error) {
            continue;
        }
    }
    
    updateDataStatus('error', 'Dataset not found');
}

// Load Predictions
async function loadPredictions() {
    const basePath = getBasePath();
    const paths = [
        `${basePath}outputs/predictions.csv`,
        '../outputs/predictions.csv',
        'outputs/predictions.csv'
    ];
    
    for (const path of paths) {
        try {
            const response = await fetch(path);
            if (!response.ok) continue;
            
            const csvText = await response.text();
            if (csvText.includes('<!DOCTYPE') || csvText.trim() === '') continue;
            
            appData.predictions = parseCSV(csvText);
            return;
            
        } catch (error) {
            continue;
        }
    }
}

// Load Metrics
async function loadMetrics() {
    const basePath = getBasePath();
    const paths = [
        `${basePath}outputs/metrics.json`,
        '../outputs/metrics.json',
        'outputs/metrics.json'
    ];
    
    for (const path of paths) {
        try {
            const response = await fetch(path);
            if (!response.ok) continue;
            
            appData.metrics = await response.json();
            return;
            
        } catch (error) {
            continue;
        }
    }
}

// Parse CSV
function parseCSV(csvText) {
    const lines = csvText.trim().split('\n');
    const headers = lines[0].split(',').map(h => h.trim());
    
    return lines.slice(1).map(line => {
        const values = parseCSVLine(line);
        const row = {};
        headers.forEach((header, i) => {
            let value = values[i];
            const num = parseFloat(value);
            row[header] = isNaN(num) ? value : num;
        });
        return row;
    });
}

// Parse CSV Line
function parseCSVLine(line) {
    const result = [];
    let current = '';
    let inQuotes = false;
    
    for (let i = 0; i < line.length; i++) {
        const char = line[i];
        
        if (char === '"') {
            inQuotes = !inQuotes;
        } else if (char === ',' && !inQuotes) {
            result.push(current.trim());
            current = '';
        } else {
            current += char;
        }
    }
    result.push(current.trim());
    
    return result;
}

// Update Data Status
function updateDataStatus(status, text) {
    const dot = document.getElementById('data-status-dot');
    const textEl = document.getElementById('data-status-text');
    
    if (dot) dot.className = 'status-dot ' + status;
    if (textEl) textEl.textContent = text;
}

// Populate Filters
function populateFilters() {
    if (!appData.dataset || appData.dataset.length === 0) return;
    
    const data = appData.dataset;
    const firstRow = data[0];
    
    const buildingFilter = document.getElementById('building-filter');
    if (buildingFilter && firstRow.building_id !== undefined) {
        const buildings = [...new Set(data.map(row => row.building_id))].sort();
        buildings.forEach(building => {
            const option = document.createElement('option');
            option.value = building;
            option.textContent = building;
            buildingFilter.appendChild(option);
        });
    }
    
    const sortColumn = document.getElementById('sort-column');
    if (sortColumn) {
        Object.keys(firstRow).forEach(column => {
            const option = document.createElement('option');
            option.value = column;
            option.textContent = column;
            sortColumn.appendChild(option);
        });
    }
}

// Render Home Metrics
function renderHomeMetrics() {
    if (!appData.dataset || appData.dataset.length === 0) return;
    
    const data = appData.dataset;
    
    const energyCol = data[0].consumption_kwh !== undefined ? 'consumption_kwh' : 
                      data[0].energy_consumption_kwh !== undefined ? 'energy_consumption_kwh' : 
                      data[0].actual !== undefined ? 'actual' : null;
    
    document.getElementById('total-records').textContent = data.length.toLocaleString();
    
    if (energyCol) {
        const total = data.reduce((sum, row) => sum + (row[energyCol] || 0), 0);
        document.getElementById('total-consumption').textContent = (total / 1000000).toFixed(2) + 'M';
        
        const avg = total / data.length;
        document.getElementById('avg-consumption').textContent = avg.toFixed(1);
    }
    
    if (data[0].building_id !== undefined) {
        const buildings = new Set(data.map(row => row.building_id));
        document.getElementById('total-buildings').textContent = buildings.size;
    } else {
        document.getElementById('total-buildings').textContent = '3';
    }
}

// Render Analytics Charts
function renderAnalyticsCharts() {
    console.log('=== Rendering analytics charts ===');
    console.log('Dataset available:', appData.dataset ? appData.dataset.length + ' rows' : 'null');
    
    if (!appData.dataset || appData.dataset.length === 0) {
        console.error('No dataset available for rendering charts');
        return;
    }
    
    try {
        console.log('Rendering stats...');
        renderAnalyticsStats();
        
        console.log('Rendering main chart...');
        renderMainChart();
        
        console.log('Rendering hourly chart...');
        renderHourlyChart();
        
        console.log('Rendering weekly chart...');
        renderWeeklyChart();
        
        console.log('Rendering temp chart...');
        renderTempChart();
        
        console.log('Rendering monthly chart...');
        renderMonthlyChart();
        
        console.log('Rendering heatmap chart...');
        renderHeatmapChart();
        
        console.log('Rendering building pie chart...');
        renderBuildingPieChart();
        
        console.log('Rendering building trend chart...');
        renderBuildingTrendChart();
        
        console.log('=== All charts rendered ===');
    } catch (error) {
        console.error('Error rendering analytics charts:', error);
    }
}

// Render Analytics Summary Stats
function renderAnalyticsStats() {
    if (!appData.dataset) return;
    
    const data = appData.dataset;
    const energyCol = data[0].consumption_kwh !== undefined ? 'consumption_kwh' : 
                      data[0].energy_consumption_kwh !== undefined ? 'energy_consumption_kwh' : 'actual';
    
    // Peak consumption
    const maxConsumption = Math.max(...data.map(row => row[energyCol] || 0));
    document.getElementById('peak-consumption').textContent = maxConsumption.toFixed(1) + ' kWh';
    
    // Min consumption
    const minConsumption = Math.min(...data.filter(row => row[energyCol] > 0).map(row => row[energyCol]));
    document.getElementById('min-consumption').textContent = minConsumption.toFixed(1) + ' kWh';
    
    // Peak hour
    const hourlyData = {};
    data.forEach(row => {
        let hour;
        if (row.hour !== undefined) {
            hour = row.hour;
        } else {
            const dateCol = row.datetime !== undefined ? 'datetime' : 'timestamp';
            const timePart = row[dateCol].split(' ')[1];
            hour = parseInt(timePart.split(':')[0]);
        }
        if (!hourlyData[hour]) hourlyData[hour] = 0;
        hourlyData[hour] += row[energyCol] || 0;
    });
    
    const peakHour = Object.entries(hourlyData).sort((a, b) => b[1] - a[1])[0];
    document.getElementById('peak-hour').textContent = peakHour ? `${peakHour[0]}:00` : '--';
    
    // Temperature correlation (simplified)
    if (data[0].temperature_c !== undefined) {
        const temps = data.map(row => row.temperature_c);
        const energy = data.map(row => row[energyCol]);
        const corr = calculateCorrelation(temps, energy);
        document.getElementById('temp-correlation').textContent = corr.toFixed(3);
    } else {
        document.getElementById('temp-correlation').textContent = 'N/A';
    }
}

// Calculate Pearson correlation
function calculateCorrelation(x, y) {
    const n = x.length;
    const sumX = x.reduce((a, b) => a + b, 0);
    const sumY = y.reduce((a, b) => a + b, 0);
    const sumXY = x.reduce((total, xi, i) => total + xi * y[i], 0);
    const sumX2 = x.reduce((total, xi) => total + xi * xi, 0);
    const sumY2 = y.reduce((total, yi) => total + yi * yi, 0);
    
    const numerator = n * sumXY - sumX * sumY;
    const denominator = Math.sqrt((n * sumX2 - sumX * sumX) * (n * sumY2 - sumY * sumY));
    
    return denominator === 0 ? 0 : numerator / denominator;
}

// Render Main Chart
function renderMainChart() {
    if (!appData.dataset) return;
    
    const chartType = document.getElementById('chart-type').value;
    const buildingFilter = document.getElementById('building-filter').value;
    
    let data = appData.dataset;
    
    if (buildingFilter !== 'all') {
        data = data.filter(row => row.building_id === buildingFilter);
    }
    
    // Apply time range filter
    const timeRange = document.getElementById('time-range');
    if (timeRange && timeRange.value !== 'all') {
        const days = parseInt(timeRange.value);
        const dateCol = data[0].datetime !== undefined ? 'datetime' : 'timestamp';
        const dates = data.map(row => new Date(row[dateCol])).filter(d => !isNaN(d));
        if (dates.length > 0) {
            const maxDate = new Date(Math.max(...dates));
            const cutoffDate = new Date(maxDate);
            cutoffDate.setDate(cutoffDate.getDate() - days);
            data = data.filter(row => new Date(row[dateCol]) >= cutoffDate);
        }
    }
    
    if (data.length === 0) {
        Plotly.purge('main-chart');
        return;
    }
    
    const energyCol = data[0].consumption_kwh !== undefined ? 'consumption_kwh' : 
                      data[0].energy_consumption_kwh !== undefined ? 'energy_consumption_kwh' : 'actual';
    
    let traces = [];
    // Deep copy layout to prevent axis configuration issues when switching chart types
    let layout = { 
        ...plotlyLayout,
        xaxis: { ...plotlyLayout.xaxis },
        yaxis: { ...plotlyLayout.yaxis }
    };
    
    // Clear the chart container first to ensure clean rendering
    Plotly.purge('main-chart');
    
    if (chartType === 'timeseries') {
        const dateCol = data[0].datetime !== undefined ? 'datetime' : 'timestamp';
        const dailyData = {};
        
        data.forEach(row => {
            const dateValue = row[dateCol];
            if (!dateValue) return;
            const date = String(dateValue).split(' ')[0];
            if (!dailyData[date]) dailyData[date] = 0;
            dailyData[date] += row[energyCol] || 0;
        });
        
        const dates = Object.keys(dailyData).sort();
        const values = dates.map(d => dailyData[d]);
        
        if (dates.length === 0) {
            console.error('No dates found for timeseries');
            return;
        }
        
        traces.push({
            x: dates,
            y: values,
            type: 'scatter',
            mode: 'lines',
            fill: 'tozeroy',
            line: { color: '#c8e84b', width: 2 },
            fillcolor: 'rgba(200, 232, 75, 0.15)'
        });
        
        layout.title = { text: 'DAILY ENERGY CONSUMPTION TREND', font: { family: 'Oswald', size: 18 } };
        layout.xaxis.title = 'Date';
        layout.yaxis.title = 'Energy Consumption (kWh)';
        
    } else if (chartType === 'distribution') {
        const values = data.map(row => row[energyCol]);
        
        traces.push({
            x: values,
            type: 'histogram',
            nbinsx: 50,
            marker: { color: '#c8e84b', opacity: 0.7 }
        });
        
        layout.title = { text: 'ENERGY CONSUMPTION DISTRIBUTION', font: { family: 'Oswald', size: 18 } };
        layout.xaxis.title = 'Energy Consumption (kWh)';
        layout.yaxis.title = 'Frequency';
        
    } else if (chartType === 'comparison') {
        const buildingData = {};
        
        appData.dataset.forEach(row => {
            const building = row.building_id || 'Unknown';
            if (!buildingData[building]) buildingData[building] = 0;
            buildingData[building] += row[energyCol] || 0;
        });
        
        const buildings = Object.keys(buildingData);
        const values = buildings.map(b => buildingData[b]);
        
        traces.push({
            x: buildings,
            y: values,
            type: 'bar',
            marker: { color: '#c8e84b' }
        });
        
        layout.title = { text: 'TOTAL CONSUMPTION BY BUILDING', font: { family: 'Oswald', size: 18 } };
        layout.xaxis.title = 'Building ID';
        layout.yaxis.title = 'Total Energy Consumption (kWh)';
        
    } else if (chartType === 'heatmap') {
        // Day vs Hour heatmap
        const dayNames = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
        const heatmapData = {};
        const counts = {};
        
        data.forEach(row => {
            let hour, dayOfWeek;
            
            // Get hour
            if (row.hour !== undefined) {
                hour = row.hour;
            } else {
                const dateCol = row.datetime !== undefined ? 'datetime' : 'timestamp';
                const dateValue = row[dateCol];
                if (!dateValue) return;
                const parts = String(dateValue).split(' ');
                if (parts.length > 1) {
                    const timePart = parts[1];
                    hour = parseInt(timePart.split(':')[0]);
                } else {
                    return;
                }
            }
            
            // Get day of week (convert 1-7 to 0-6)
            if (row.day_of_week !== undefined) {
                // Dataset uses 1-7 (Mon=1, Sun=7), convert to 0-6
                dayOfWeek = row.day_of_week - 1;
                if (dayOfWeek < 0) dayOfWeek = 6;
            } else {
                const dateCol = row.datetime !== undefined ? 'datetime' : 'timestamp';
                const date = new Date(row[dateCol]);
                if (isNaN(date.getTime())) return;
                dayOfWeek = date.getDay();
                // Convert Sunday=0 to 6, Mon=1 to 0, etc.
                dayOfWeek = dayOfWeek === 0 ? 6 : dayOfWeek - 1;
            }
            
            if (hour === undefined || dayOfWeek === undefined) return;
            
            const key = `${dayOfWeek}-${hour}`;
            if (!heatmapData[key]) {
                heatmapData[key] = 0;
                counts[key] = 0;
            }
            heatmapData[key] += row[energyCol] || 0;
            counts[key]++;
        });
        
        const z = [];
        for (let day = 0; day < 7; day++) {
            const row = [];
            for (let hour = 0; hour < 24; hour++) {
                const key = `${day}-${hour}`;
                const avg = counts[key] ? heatmapData[key] / counts[key] : 0;
                row.push(avg);
            }
            z.push(row);
        }
        
        traces.push({
            z: z,
            x: Array.from({length: 24}, (_, i) => `${i}:00`),
            y: dayNames,
            type: 'heatmap',
            colorscale: [
                [0, '#0d1f0d'],
                [0.25, '#1a3a1a'],
                [0.5, '#2a5a2a'],
                [0.75, '#6a9a3a'],
                [1, '#c8e84b']
            ],
            showscale: true,
            colorbar: {
                title: 'kWh',
                titlefont: { color: '#e0e0e0' },
                tickfont: { color: '#e0e0e0' }
            }
        });
        
        layout.title = { text: 'CONSUMPTION HEATMAP', font: { family: 'Oswald', size: 18 } };
        layout.xaxis.title = 'Hour of Day';
        layout.yaxis.title = '';
    }
    
    layout.height = 450;
    
    Plotly.newPlot('main-chart', traces, layout, plotlyConfig);
}

// Render Hourly Chart
function renderHourlyChart() {
    if (!appData.dataset) return;
    
    try {
        const data = appData.dataset;
        const energyCol = data[0].consumption_kwh !== undefined ? 'consumption_kwh' : 
                          data[0].energy_consumption_kwh !== undefined ? 'energy_consumption_kwh' : 'actual';
        
        const hourlyData = {};
        const hourlyCounts = {};
        
        data.forEach(row => {
            let hour;
            if (row.hour !== undefined) {
                hour = row.hour;
            } else {
                const dateCol = row.datetime !== undefined ? 'datetime' : 'timestamp';
                const timePart = row[dateCol].split(' ')[1];
                hour = parseInt(timePart.split(':')[0]);
            }
            
            if (!hourlyData[hour]) {
                hourlyData[hour] = 0;
                hourlyCounts[hour] = 0;
            }
            hourlyData[hour] += row[energyCol] || 0;
            hourlyCounts[hour]++;
        });
        
        const hours = Object.keys(hourlyData).sort((a, b) => a - b);
        const avgValues = hours.map(h => hourlyData[h] / hourlyCounts[h]);
        
        const traces = [{
            x: hours,
            y: avgValues,
            type: 'scatter',
            mode: 'lines+markers',
            line: { color: '#c8e84b', width: 3 },
            marker: { size: 8, color: '#c8e84b' }
        }];
        
        const layout = {
            paper_bgcolor: 'rgba(0,0,0,0)',
            plot_bgcolor: 'rgba(0,0,0,0)',
            font: { color: '#e0e0e0', family: 'Inter' },
            margin: { t: 50, r: 30, b: 50, l: 60 },
            title: { text: 'AVERAGE CONSUMPTION BY HOUR', font: { family: 'Oswald', size: 16 } },
            xaxis: { 
                gridcolor: 'rgba(200, 232, 75, 0.1)',
                linecolor: 'rgba(200, 232, 75, 0.2)',
                title: 'Hour'
            },
            yaxis: { 
                gridcolor: 'rgba(200, 232, 75, 0.1)',
                linecolor: 'rgba(200, 232, 75, 0.2)',
                title: 'Avg Consumption (kWh)'
            },
            height: 350
        };
        
        Plotly.newPlot('hourly-chart', traces, layout, plotlyConfig);
        console.log('Hourly chart rendered');
    } catch (error) {
        console.error('Error rendering hourly chart:', error);
    }
}

// Render Weekly Chart
function renderWeeklyChart() {
    if (!appData.dataset) return;
    
    try {
        const data = appData.dataset;
        const energyCol = data[0].consumption_kwh !== undefined ? 'consumption_kwh' : 
                          data[0].energy_consumption_kwh !== undefined ? 'energy_consumption_kwh' : 'actual';
        
        const dayNames = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
        const weeklyData = {};
        const weeklyCounts = {};
        
        data.forEach(row => {
            let dayOfWeek;
            if (row.day_of_week !== undefined) {
                dayOfWeek = row.day_of_week;
            } else {
                const dateCol = row.datetime !== undefined ? 'datetime' : 'timestamp';
                const date = new Date(row[dateCol]);
                dayOfWeek = date.getDay();
                dayOfWeek = dayOfWeek === 0 ? 6 : dayOfWeek - 1;
            }
            
            if (!weeklyData[dayOfWeek]) {
                weeklyData[dayOfWeek] = 0;
                weeklyCounts[dayOfWeek] = 0;
            }
            weeklyData[dayOfWeek] += row[energyCol] || 0;
            weeklyCounts[dayOfWeek]++;
        });
        
        const days = [0, 1, 2, 3, 4, 5, 6];
        const avgValues = days.map(d => (weeklyData[d] || 0) / (weeklyCounts[d] || 1));
        
        const traces = [{
            x: dayNames,
            y: avgValues,
            type: 'bar',
            marker: { color: '#c8e84b' }
        }];
        
        const layout = {
            paper_bgcolor: 'rgba(0,0,0,0)',
            plot_bgcolor: 'rgba(0,0,0,0)',
            font: { color: '#e0e0e0', family: 'Inter' },
            margin: { t: 50, r: 30, b: 50, l: 60 },
            title: { text: 'CONSUMPTION BY DAY OF WEEK', font: { family: 'Oswald', size: 16 } },
            xaxis: { 
                gridcolor: 'rgba(200, 232, 75, 0.1)',
                linecolor: 'rgba(200, 232, 75, 0.2)',
                title: 'Day'
            },
            yaxis: { 
                gridcolor: 'rgba(200, 232, 75, 0.1)',
                linecolor: 'rgba(200, 232, 75, 0.2)',
                title: 'Avg Consumption (kWh)'
            },
            height: 350
        };
        
        Plotly.newPlot('weekly-chart', traces, layout, plotlyConfig);
        console.log('Weekly chart rendered');
    } catch (error) {
        console.error('Error rendering weekly chart:', error);
    }
}

// Render Data Explorer
function renderDataExplorer() {
    if (!appData.dataset) return;
    
    const data = appData.dataset;
    
    document.getElementById('data-total-records').textContent = data.length.toLocaleString();
    document.getElementById('data-features').textContent = Object.keys(data[0]).length;
    
    const dateCol = data[0].datetime !== undefined ? 'datetime' : 'timestamp';
    const dates = data.map(row => new Date(row[dateCol])).filter(d => !isNaN(d));
    if (dates.length > 0) {
        const minDate = new Date(Math.min(...dates));
        const maxDate = new Date(Math.max(...dates));
        const days = Math.round((maxDate - minDate) / (1000 * 60 * 60 * 24));
        document.getElementById('data-days').textContent = days;
    }
    
    const jsonSize = JSON.stringify(data).length;
    const memoryMB = (jsonSize / 1024 / 1024).toFixed(1);
    document.getElementById('data-memory').textContent = memoryMB + ' MB';
    
    renderDataTable();
    renderStatsTable();
}

// Render Data Table
function renderDataTable() {
    if (!appData.dataset) return;
    
    const numRows = parseInt(document.getElementById('rows-slider').value) || 25;
    const sortCol = document.getElementById('sort-column').value || Object.keys(appData.dataset[0])[0];
    
    let data = [...appData.dataset];
    
    data.sort((a, b) => {
        const aVal = a[sortCol];
        const bVal = b[sortCol];
        if (typeof aVal === 'number' && typeof bVal === 'number') {
            return bVal - aVal;
        }
        return String(bVal).localeCompare(String(aVal));
    });
    
    data = data.slice(0, numRows);
    
    const table = document.getElementById('data-preview-table');
    const headers = Object.keys(appData.dataset[0]);
    
    table.querySelector('thead').innerHTML = '<tr>' + 
        headers.map(h => `<th>${h}</th>`).join('') + '</tr>';
    
    table.querySelector('tbody').innerHTML = data.map(row => 
        '<tr>' + headers.map(h => {
            const val = row[h];
            return `<td>${typeof val === 'number' ? val.toFixed(2) : val}</td>`;
        }).join('') + '</tr>'
    ).join('');
}

// Render Stats Table
function renderStatsTable() {
    if (!appData.dataset) return;
    
    const data = appData.dataset;
    const numericCols = Object.keys(data[0]).filter(col => typeof data[0][col] === 'number');
    
    const stats = numericCols.map(col => {
        const values = data.map(row => row[col]).filter(v => !isNaN(v)).sort((a, b) => a - b);
        const n = values.length;
        
        if (n === 0) return null;
        
        const sum = values.reduce((a, b) => a + b, 0);
        const mean = sum / n;
        const variance = values.reduce((acc, val) => acc + Math.pow(val - mean, 2), 0) / n;
        const std = Math.sqrt(variance);
        
        const percentile = (p) => {
            const idx = Math.floor(p * n);
            return values[Math.min(idx, n - 1)];
        };
        
        return {
            feature: col,
            count: n,
            mean: mean,
            std: std,
            min: values[0],
            q25: percentile(0.25),
            q50: percentile(0.50),
            q75: percentile(0.75),
            max: values[n - 1]
        };
    }).filter(s => s !== null);
    
    const tbody = document.querySelector('#stats-table tbody');
    tbody.innerHTML = stats.map(s => `
        <tr>
            <td><strong>${s.feature}</strong></td>
            <td>${s.count.toFixed(0)}</td>
            <td>${s.mean.toFixed(2)}</td>
            <td>${s.std.toFixed(2)}</td>
            <td>${s.min.toFixed(2)}</td>
            <td>${s.q25.toFixed(2)}</td>
            <td>${s.q50.toFixed(2)}</td>
            <td>${s.q75.toFixed(2)}</td>
            <td>${s.max.toFixed(2)}</td>
        </tr>
    `).join('');
}

// Render Model Evaluation
function renderModelEvaluation() {
    if (!appData.metrics) return;
    
    const metrics = appData.metrics.models || appData.metrics;
    
    const modelNames = {
        'linear_regression': 'Linear Regression',
        'random_forest': 'Random Forest',
        'gradient_boosted_trees': 'Gradient Boosted Trees',
        'gbt': 'Gradient Boosted Trees'
    };
    
    const modelsGrid = document.getElementById('models-metrics');
    modelsGrid.innerHTML = '';
    
    const validModels = [];
    
    for (const [key, data] of Object.entries(metrics)) {
        if (!data.rmse) continue;
        
        validModels.push({ key, data, name: modelNames[key] || key });
        
        const card = document.createElement('div');
        card.className = 'model-card';
        card.innerHTML = `
            <h4>${modelNames[key] || key}</h4>
            <div class="model-metrics">
                <div class="model-metric">
                    <div class="model-metric-label">RMSE</div>
                    <div class="model-metric-value">${data.rmse.toFixed(4)}</div>
                </div>
                <div class="model-metric">
                    <div class="model-metric-label">MAE</div>
                    <div class="model-metric-value">${data.mae.toFixed(4)}</div>
                </div>
                <div class="model-metric">
                    <div class="model-metric-label">R2</div>
                    <div class="model-metric-value">${data.r2.toFixed(4)}</div>
                </div>
            </div>
        `;
        modelsGrid.appendChild(card);
    }
    
    if (validModels.length > 0) {
        renderComparisonChart(validModels);
    }
    
    if (appData.predictions) {
        renderPredictionsChart();
    }
}

// Render Comparison Chart
function renderComparisonChart(models) {
    const names = models.map(m => m.name);
    const rmseValues = models.map(m => m.data.rmse);
    const maeValues = models.map(m => m.data.mae);
    const r2Values = models.map(m => m.data.r2);
    
    const traces = [
        {
            x: names,
            y: rmseValues,
            type: 'bar',
            name: 'RMSE',
            marker: { color: '#c8e84b' },
            xaxis: 'x',
            yaxis: 'y'
        },
        {
            x: names,
            y: maeValues,
            type: 'bar',
            name: 'MAE',
            marker: { color: '#9cb83a' },
            xaxis: 'x2',
            yaxis: 'y2'
        },
        {
            x: names,
            y: r2Values,
            type: 'bar',
            name: 'R2',
            marker: { color: '#6a8a28' },
            xaxis: 'x3',
            yaxis: 'y3'
        }
    ];
    
    const layout = {
        ...plotlyLayout,
        grid: { rows: 1, columns: 3, pattern: 'independent' },
        annotations: [
            { text: 'RMSE', x: 0.12, y: 1.08, xref: 'paper', yref: 'paper', showarrow: false, font: { color: '#e0e0e0', family: 'Oswald' } },
            { text: 'MAE', x: 0.5, y: 1.08, xref: 'paper', yref: 'paper', showarrow: false, font: { color: '#e0e0e0', family: 'Oswald' } },
            { text: 'R-SQUARED', x: 0.88, y: 1.08, xref: 'paper', yref: 'paper', showarrow: false, font: { color: '#e0e0e0', family: 'Oswald' } }
        ],
        showlegend: false,
        height: 400
    };
    
    Plotly.newPlot('comparison-chart', traces, layout, plotlyConfig);
}

// Render Predictions Chart
function renderPredictionsChart() {
    if (!appData.predictions || appData.predictions.length === 0) return;
    
    const data = appData.predictions.slice(0, 200);
    
    const actualCol = data[0].actual !== undefined ? 'actual' : null;
    const predCol = data[0].prediction !== undefined ? 'prediction' : 
                   data[0].predicted !== undefined ? 'predicted' : null;
    
    if (!actualCol || !predCol) return;
    
    const indices = data.map((_, i) => i);
    const actuals = data.map(row => row[actualCol]);
    const predictions = data.map(row => row[predCol]);
    
    const traces = [
        {
            x: indices,
            y: actuals,
            type: 'scatter',
            mode: 'lines',
            name: 'Actual',
            line: { color: '#ffffff', width: 2 }
        },
        {
            x: indices,
            y: predictions,
            type: 'scatter',
            mode: 'lines',
            name: 'Predicted',
            line: { color: '#c8e84b', width: 2 }
        }
    ];
    
    const layout = {
        ...plotlyLayout,
        title: { text: 'MODEL PREDICTIONS VS ACTUAL', font: { family: 'Oswald', size: 16 } },
        xaxis: { ...plotlyLayout.xaxis, title: 'Sample Index' },
        yaxis: { ...plotlyLayout.yaxis, title: 'Energy Consumption (kWh)' },
        legend: {
            orientation: 'h',
            y: 1.1,
            x: 0.5,
            xanchor: 'center',
            font: { color: '#e0e0e0' }
        },
        height: 400
    };
    
    Plotly.newPlot('predictions-chart', traces, layout, plotlyConfig);
}

// Render Temperature vs Consumption Chart
function renderTempChart() {
    if (!appData.dataset) return;
    
    try {
        const data = appData.dataset;
        const energyCol = data[0].consumption_kwh !== undefined ? 'consumption_kwh' : 
                          data[0].energy_consumption_kwh !== undefined ? 'energy_consumption_kwh' : 'actual';
        
        if (data[0].temperature_c === undefined) {
            const container = document.getElementById('temp-chart');
            if (container) container.innerHTML = '<p style="color:#8a9a8a;text-align:center;padding:50px;">Temperature data not available</p>';
            return;
        }
        
        // Sample data for scatter plot
        const sampleSize = Math.min(1000, data.length);
        const step = Math.floor(data.length / sampleSize);
        const sampledData = data.filter((_, i) => i % step === 0);
        
        const traces = [{
            x: sampledData.map(row => row.temperature_c),
            y: sampledData.map(row => row[energyCol]),
            mode: 'markers',
            type: 'scatter',
            marker: {
                color: '#c8e84b',
                size: 6,
                opacity: 0.5
            }
        }];
        
        const layout = {
            paper_bgcolor: 'rgba(0,0,0,0)',
            plot_bgcolor: 'rgba(0,0,0,0)',
            font: { color: '#e0e0e0', family: 'Inter' },
            margin: { t: 50, r: 30, b: 50, l: 60 },
            title: { text: 'TEMPERATURE VS CONSUMPTION', font: { family: 'Oswald', size: 16 } },
            xaxis: { 
                gridcolor: 'rgba(200, 232, 75, 0.1)',
                linecolor: 'rgba(200, 232, 75, 0.2)',
                title: 'Temperature (°C)'
            },
            yaxis: { 
                gridcolor: 'rgba(200, 232, 75, 0.1)',
                linecolor: 'rgba(200, 232, 75, 0.2)',
                title: 'Energy Consumption (kWh)'
            },
            height: 350
        };
        
        Plotly.newPlot('temp-chart', traces, layout, plotlyConfig);
        console.log('Temp chart rendered');
    } catch (error) {
        console.error('Error rendering temp chart:', error);
    }
}

// Render Monthly Chart
function renderMonthlyChart() {
    if (!appData.dataset) return;
    
    try {
        const data = appData.dataset;
        const energyCol = data[0].consumption_kwh !== undefined ? 'consumption_kwh' : 
                          data[0].energy_consumption_kwh !== undefined ? 'energy_consumption_kwh' : 'actual';
        
        const monthNames = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
        const monthlyData = {};
        const monthlyCounts = {};
        
        data.forEach(row => {
            let month;
            if (row.month !== undefined) {
                month = row.month - 1;
            } else {
                const dateCol = row.datetime !== undefined ? 'datetime' : 'timestamp';
                const date = new Date(row[dateCol]);
                month = date.getMonth();
            }
            
            if (!monthlyData[month]) {
                monthlyData[month] = 0;
                monthlyCounts[month] = 0;
            }
            monthlyData[month] += row[energyCol] || 0;
            monthlyCounts[month]++;
        });
        
        const months = Object.keys(monthlyData).sort((a, b) => a - b);
        const avgValues = months.map(m => monthlyData[m] / monthlyCounts[m]);
        
        const traces = [{
            x: months.map(m => monthNames[m]),
            y: avgValues,
            type: 'bar',
            marker: { 
                color: avgValues.map(v => {
                    const max = Math.max(...avgValues);
                    const min = Math.min(...avgValues);
                    const normalized = (v - min) / (max - min);
                    return `rgba(200, 232, 75, ${0.4 + normalized * 0.6})`;
                })
            }
        }];
        
        const layout = {
            paper_bgcolor: 'rgba(0,0,0,0)',
            plot_bgcolor: 'rgba(0,0,0,0)',
            font: { color: '#e0e0e0', family: 'Inter' },
            margin: { t: 50, r: 30, b: 50, l: 60 },
            title: { text: 'MONTHLY CONSUMPTION PATTERN', font: { family: 'Oswald', size: 16 } },
            xaxis: { 
                gridcolor: 'rgba(200, 232, 75, 0.1)',
                linecolor: 'rgba(200, 232, 75, 0.2)',
                title: 'Month'
            },
            yaxis: { 
                gridcolor: 'rgba(200, 232, 75, 0.1)',
                linecolor: 'rgba(200, 232, 75, 0.2)',
                title: 'Avg Consumption (kWh)'
            },
            height: 350
        };
        
        Plotly.newPlot('monthly-chart', traces, layout, plotlyConfig);
        console.log('Monthly chart rendered');
    } catch (error) {
        console.error('Error rendering monthly chart:', error);
    }
}

// Render Heatmap Chart
function renderHeatmapChart() {
    if (!appData.dataset) return;
    
    try {
        const data = appData.dataset;
        const energyCol = data[0].consumption_kwh !== undefined ? 'consumption_kwh' : 
                          data[0].energy_consumption_kwh !== undefined ? 'energy_consumption_kwh' : 'actual';
        
        const dayNames = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
        const heatmapData = {};
        const counts = {};
        
        // Build heatmap: day of week vs hour
        data.forEach(row => {
            let hour, dayOfWeek;
            
            if (row.hour !== undefined) {
                hour = row.hour;
            } else {
                const dateCol = row.datetime !== undefined ? 'datetime' : 'timestamp';
                const timePart = row[dateCol].split(' ')[1];
                hour = parseInt(timePart.split(':')[0]);
            }
            
            if (row.day_of_week !== undefined) {
                dayOfWeek = row.day_of_week;
            } else {
                const dateCol = row.datetime !== undefined ? 'datetime' : 'timestamp';
                const date = new Date(row[dateCol]);
                dayOfWeek = date.getDay();
                dayOfWeek = dayOfWeek === 0 ? 6 : dayOfWeek - 1;
            }
            
            const key = `${dayOfWeek}-${hour}`;
            if (!heatmapData[key]) {
                heatmapData[key] = 0;
                counts[key] = 0;
            }
            heatmapData[key] += row[energyCol] || 0;
            counts[key]++;
        });
        
        // Build z matrix
        const z = [];
        for (let day = 0; day < 7; day++) {
            const row = [];
            for (let hour = 0; hour < 24; hour++) {
                const key = `${day}-${hour}`;
                const avg = counts[key] ? heatmapData[key] / counts[key] : 0;
                row.push(avg);
            }
            z.push(row);
        }
        
        const traces = [{
            z: z,
            x: Array.from({length: 24}, (_, i) => `${i}:00`),
            y: dayNames,
            type: 'heatmap',
            colorscale: [
                [0, '#0d1f0d'],
                [0.25, '#1a3a1a'],
                [0.5, '#2a5a2a'],
                [0.75, '#6a9a3a'],
                [1, '#c8e84b']
            ],
            showscale: true,
            colorbar: {
                title: 'kWh',
                titlefont: { color: '#e0e0e0' },
                tickfont: { color: '#e0e0e0' }
            }
        }];
        
        const layout = {
            paper_bgcolor: 'rgba(0,0,0,0)',
            plot_bgcolor: 'rgba(0,0,0,0)',
            font: { color: '#e0e0e0', family: 'Inter' },
            margin: { t: 50, r: 30, b: 50, l: 60 },
            title: { text: 'CONSUMPTION HEATMAP (DAY vs HOUR)', font: { family: 'Oswald', size: 16 } },
            xaxis: { 
                gridcolor: 'rgba(200, 232, 75, 0.1)',
                linecolor: 'rgba(200, 232, 75, 0.2)',
                title: 'Hour of Day',
                tickangle: -45
            },
            yaxis: { 
                gridcolor: 'rgba(200, 232, 75, 0.1)',
                linecolor: 'rgba(200, 232, 75, 0.2)',
                title: ''
            },
            height: 350
        };
        
        Plotly.newPlot('heatmap-chart', traces, layout, plotlyConfig);
        console.log('Heatmap chart rendered');
    } catch (error) {
        console.error('Error rendering heatmap chart:', error);
    }
}

// Render Building Pie Chart
function renderBuildingPieChart() {
    if (!appData.dataset) return;
    
    try {
        const data = appData.dataset;
        const energyCol = data[0].consumption_kwh !== undefined ? 'consumption_kwh' : 
                          data[0].energy_consumption_kwh !== undefined ? 'energy_consumption_kwh' : 'actual';
        
        if (data[0].building_id === undefined) {
            const container = document.getElementById('building-pie-chart');
            if (container) container.innerHTML = '<p style="color:#8a9a8a;text-align:center;padding:50px;">Building data not available</p>';
            return;
        }
        
        const buildingData = {};
        data.forEach(row => {
            const building = row.building_id || 'Unknown';
            if (!buildingData[building]) buildingData[building] = 0;
            buildingData[building] += row[energyCol] || 0;
        });
        
        const buildings = Object.keys(buildingData);
        const values = buildings.map(b => buildingData[b]);
        
        const traces = [{
            values: values,
            labels: buildings,
            type: 'pie',
            hole: 0.4,
            marker: {
                colors: ['#c8e84b', '#9cb83a', '#6a8a28', '#4a6a18']
            },
            textinfo: 'label+percent',
            textfont: { color: '#ffffff' }
        }];
        
        const layout = {
            paper_bgcolor: 'rgba(0,0,0,0)',
            plot_bgcolor: 'rgba(0,0,0,0)',
            font: { color: '#e0e0e0', family: 'Inter' },
            margin: { t: 50, r: 30, b: 50, l: 60 },
            title: { text: 'CONSUMPTION BY BUILDING', font: { family: 'Oswald', size: 16 } },
            showlegend: true,
            legend: { font: { color: '#e0e0e0' } },
            height: 350
        };
        
        Plotly.newPlot('building-pie-chart', traces, layout, plotlyConfig);
        console.log('Building pie chart rendered');
    } catch (error) {
        console.error('Error rendering building pie chart:', error);
    }
}

// Render Building Trend Chart
function renderBuildingTrendChart() {
    if (!appData.dataset) return;
    
    try {
        const data = appData.dataset;
        const energyCol = data[0].consumption_kwh !== undefined ? 'consumption_kwh' : 
                          data[0].energy_consumption_kwh !== undefined ? 'energy_consumption_kwh' : 'actual';
        
        if (data[0].building_id === undefined) {
            const container = document.getElementById('building-trend-chart');
            if (container) container.innerHTML = '<p style="color:#8a9a8a;text-align:center;padding:50px;">Building data not available</p>';
            return;
        }
        
        const dateCol = data[0].datetime !== undefined ? 'datetime' : 'timestamp';
        const buildingData = {};
        
        data.forEach(row => {
            const building = row.building_id;
            const date = row[dateCol].split(' ')[0];
            
            if (!buildingData[building]) buildingData[building] = {};
            if (!buildingData[building][date]) buildingData[building][date] = 0;
            buildingData[building][date] += row[energyCol] || 0;
        });
        
        const colors = ['#c8e84b', '#9cb83a', '#6a8a28'];
        const traces = Object.keys(buildingData).map((building, i) => {
            const dates = Object.keys(buildingData[building]).sort();
            // Sample every 7th day
            const sampledDates = dates.filter((_, idx) => idx % 7 === 0);
            const values = sampledDates.map(d => buildingData[building][d]);
            
            return {
                x: sampledDates,
                y: values,
                type: 'scatter',
                mode: 'lines',
                name: building,
                line: { color: colors[i % colors.length], width: 2 }
            };
        });
        
        const layout = {
            paper_bgcolor: 'rgba(0,0,0,0)',
            plot_bgcolor: 'rgba(0,0,0,0)',
            font: { color: '#e0e0e0', family: 'Inter' },
            margin: { t: 50, r: 30, b: 50, l: 60 },
            title: { text: 'BUILDING CONSUMPTION TRENDS', font: { family: 'Oswald', size: 16 } },
            xaxis: { 
                gridcolor: 'rgba(200, 232, 75, 0.1)',
                linecolor: 'rgba(200, 232, 75, 0.2)',
                title: 'Date'
            },
            yaxis: { 
                gridcolor: 'rgba(200, 232, 75, 0.1)',
                linecolor: 'rgba(200, 232, 75, 0.2)',
                title: 'Daily Consumption (kWh)'
            },
            legend: { 
                orientation: 'h', 
                y: 1.1, 
                font: { color: '#e0e0e0' } 
            },
            height: 350
        };
        
        Plotly.newPlot('building-trend-chart', traces, layout, plotlyConfig);
        console.log('Building trend chart rendered');
    } catch (error) {
        console.error('Error rendering building trend chart:', error);
    }
}

// Make functions and data globally accessible
window.navigateTo = navigateTo;
window.appData = appData;
window.renderAnalyticsCharts = renderAnalyticsCharts;

// Debug function to manually trigger chart rendering
window.testCharts = function() {
    console.log('Testing charts manually...');
    console.log('Dataset rows:', appData.dataset ? appData.dataset.length : 'null');
    if (appData.dataset) {
        renderAnalyticsCharts();
    } else {
        console.log('No dataset loaded');
    }
};

// Simple test chart to verify Plotly works
window.testPlotly = function(containerId) {
    containerId = containerId || 'hourly-chart';
    console.log('Testing Plotly on:', containerId);
    
    const container = document.getElementById(containerId);
    if (!container) {
        console.error('Container not found:', containerId);
        return;
    }
    console.log('Container found, dimensions:', container.offsetWidth, 'x', container.offsetHeight);
    
    var trace = {
        x: [1, 2, 3, 4, 5],
        y: [10, 20, 15, 25, 30],
        type: 'scatter',
        mode: 'lines+markers',
        line: { color: '#c8e84b' }
    };
    
    var layout = {
        paper_bgcolor: 'rgba(0,0,0,0)',
        plot_bgcolor: 'rgba(0,0,0,0)',
        font: { color: '#e0e0e0' },
        title: 'Test Chart',
        height: 350
    };
    
    Plotly.newPlot(containerId, [trace], layout);
    console.log('Test chart rendered');
};

// ========================================
// Chatbot Functionality
// ========================================

// Toggle chatbot visibility
function toggleChatbot() {
    const container = document.getElementById('chatbot-container');
    const fab = document.getElementById('chatbot-fab');
    
    container.classList.toggle('active');
    fab.classList.toggle('active');
    
    if (container.classList.contains('active')) {
        document.getElementById('chatbot-input').focus();
    }
}

// Handle Enter key in chat input
function handleChatKeypress(event) {
    if (event.key === 'Enter') {
        sendMessage();
    }
}

// Send user message
function sendMessage() {
    const input = document.getElementById('chatbot-input');
    const message = input.value.trim();
    
    if (!message) return;
    
    addMessage(message, 'user');
    input.value = '';
    
    // Show typing indicator
    showTypingIndicator();
    
    // Simulate bot response
    setTimeout(() => {
        hideTypingIndicator();
        const response = generateBotResponse(message);
        addMessage(response, 'bot');
    }, 1000 + Math.random() * 1000);
}

// Send suggestion message
function sendSuggestion(text) {
    document.getElementById('chatbot-input').value = text;
    sendMessage();
}

// Add message to chat
function addMessage(text, sender) {
    const messagesContainer = document.getElementById('chatbot-messages');
    
    const messageDiv = document.createElement('div');
    messageDiv.className = `chat-message ${sender}`;
    
    const avatarSvg = sender === 'bot' 
        ? '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><path d="M12 16v-4M12 8h.01"/></svg>'
        : '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>';
    
    messageDiv.innerHTML = `
        <div class="message-avatar">${avatarSvg}</div>
        <div class="message-content"><p>${text}</p></div>
    `;
    
    messagesContainer.appendChild(messageDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

// Show typing indicator
function showTypingIndicator() {
    const messagesContainer = document.getElementById('chatbot-messages');
    
    const typingDiv = document.createElement('div');
    typingDiv.className = 'chat-message bot';
    typingDiv.id = 'typing-indicator';
    typingDiv.innerHTML = `
        <div class="message-avatar">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <circle cx="12" cy="12" r="10"/><path d="M12 16v-4M12 8h.01"/>
            </svg>
        </div>
        <div class="message-content">
            <div class="typing-indicator">
                <span></span><span></span><span></span>
            </div>
        </div>
    `;
    
    messagesContainer.appendChild(typingDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

// Hide typing indicator
function hideTypingIndicator() {
    const typing = document.getElementById('typing-indicator');
    if (typing) typing.remove();
}

// Generate bot response based on user input
function generateBotResponse(userMessage) {
    const message = userMessage.toLowerCase();
    
    // Forecasting & Models
    if (message.includes('forecast') || message.includes('predict') || message.includes('model')) {
        return "🔮 Our forecasting system uses three powerful machine learning models:\n\n" +
               "• **Linear Regression** - A baseline model for trend analysis\n" +
               "• **Random Forest** - An ensemble method combining multiple decision trees\n" +
               "• **Gradient Boosted Trees** - Our best performer with R² > 0.90!\n\n" +
               "These models analyze historical consumption patterns, temperature, time of day, and day of week to predict future energy usage.";
    }
    
    // Peak hours
    if (message.includes('peak') || message.includes('high consumption') || message.includes('busy')) {
        const peakHourEl = document.getElementById('peak-hour');
        const peakHour = peakHourEl ? peakHourEl.textContent : '18:00';
        return `⚡ Based on our analysis, peak energy consumption typically occurs around **${peakHour}**.\n\n` +
               "Peak hours are usually between 5 PM - 8 PM when:\n" +
               "• People return home from work\n" +
               "• HVAC systems work harder\n" +
               "• Cooking and entertainment usage increases\n\n" +
               "💡 Consider shifting high-energy tasks to off-peak hours (10 PM - 6 AM) to save energy!";
    }
    
    // Energy saving tips
    if (message.includes('tip') || message.includes('save') || message.includes('reduce') || message.includes('efficient')) {
        return "🌱 Here are some sustainability tips to reduce energy consumption:\n\n" +
               "1. **Smart Thermostat** - Adjust temps when away (save 10-15%)\n" +
               "2. **LED Lighting** - Use 75% less energy than incandescent\n" +
               "3. **Off-Peak Usage** - Run dishwashers/laundry at night\n" +
               "4. **Standby Power** - Unplug devices or use smart power strips\n" +
               "5. **Insulation** - Seal drafts to reduce HVAC load\n\n" +
               "🌍 Small changes add up to big environmental impact!";
    }
    
    // Data & Dataset
    if (message.includes('data') || message.includes('dataset') || message.includes('record')) {
        const totalRecords = document.getElementById('total-records');
        const records = totalRecords ? totalRecords.textContent : '50,000+';
        return `📊 Our energy consumption dataset contains **${records}** records!\n\n` +
               "The data includes:\n" +
               "• Hourly consumption readings (kWh)\n" +
               "• Temperature & humidity data\n" +
               "• Day of week and holiday indicators\n" +
               "• Building identifiers\n\n" +
               "This rich dataset enables accurate pattern detection and forecasting.";
    }
    
    // PySpark & Technology
    if (message.includes('spark') || message.includes('pyspark') || message.includes('technology') || message.includes('tech')) {
        return "🚀 This project is powered by cutting-edge Big Data technology:\n\n" +
               "• **Apache PySpark** - Distributed data processing for scalability\n" +
               "• **MLlib** - Spark's machine learning library\n" +
               "• **Plotly.js** - Interactive data visualizations\n" +
               "• **ETL Pipelines** - Robust data transformation workflows\n\n" +
               "Our architecture can scale to handle millions of records efficiently!";
    }
    
    // Sustainability & Environment
    if (message.includes('sustainab') || message.includes('environment') || message.includes('green') || message.includes('carbon')) {
        return "🌍 Energy forecasting plays a crucial role in sustainability!\n\n" +
               "**Why it matters:**\n" +
               "• Reduces energy waste through better planning\n" +
               "• Enables integration of renewable energy sources\n" +
               "• Helps balance grid supply and demand\n" +
               "• Lowers carbon footprint through optimization\n\n" +
               "Accurate predictions help utilities generate only what's needed, reducing emissions! ♻️";
    }
    
    // Temperature correlation
    if (message.includes('temperature') || message.includes('weather') || message.includes('climate')) {
        return "🌡️ Temperature significantly impacts energy consumption!\n\n" +
               "Our analysis shows:\n" +
               "• **Hot days** → Higher AC usage → More consumption\n" +
               "• **Cold days** → Heating demand → More consumption\n" +
               "• **Mild weather** → Lowest energy needs\n\n" +
               "Temperature is one of our top predictive features in the forecasting models.";
    }
    
    // Greeting
    if (message.includes('hello') || message.includes('hi') || message.includes('hey') || message.includes('greet')) {
        return "Hello! 👋 Welcome to the Energy Forecasting Dashboard!\n\n" +
               "I'm EcoBot, your sustainability assistant. I can help you with:\n" +
               "• Understanding our forecasting models\n" +
               "• Energy consumption patterns\n" +
               "• Sustainability tips\n" +
               "• Data analysis insights\n\n" +
               "What would you like to know?";
    }
    
    // Thanks
    if (message.includes('thank') || message.includes('thanks')) {
        return "You're welcome! 🌱 Happy to help with your energy sustainability journey!\n\n" +
               "Feel free to ask if you have more questions about:\n" +
               "• Energy forecasting\n" +
               "• Consumption patterns\n" +
               "• Sustainability practices\n\n" +
               "Together, we can make a greener future! 🌍";
    }
    
    // Default response
    return "🤔 That's an interesting question! While I'm specialized in energy forecasting and sustainability, " +
           "I'd recommend exploring our dashboard pages for detailed insights.\n\n" +
           "You can ask me about:\n" +
           "• How our forecasting models work\n" +
           "• Peak consumption hours\n" +
           "• Energy saving tips\n" +
           "• The technology behind this project\n\n" +
           "What would you like to learn more about?";
}

// Make chatbot functions globally available
window.toggleChatbot = toggleChatbot;
window.sendMessage = sendMessage;
window.sendSuggestion = sendSuggestion;
window.handleChatKeypress = handleChatKeypress;
