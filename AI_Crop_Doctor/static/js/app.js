/**
 * AI Crop Doctor - Frontend Controller
 * Handles SPA navigation, Leaf image upload & prediction, Chart.js analytics,
 * dynamic search & filtering, history management, and AI Chat Assistant.
 */

document.addEventListener("DOMContentLoaded", () => {
    initApp();
});

let currentView = 'home';
let selectedFile = null;
let currentSampleKey = null;
let chartInstances = {};

function initApp() {
    setupNavigation();
    setupDropzone();
    setupTabs();
    setupAssistant();
    setupAuthModal();
    setupLanguageSelector();

    // Check initial hash or default to home
    const hash = window.location.hash.replace('#', '') || 'home';
    switchView(hash);
}

// ==================== 1. SPA NAVIGATION ====================
function setupNavigation() {
    const navItems = document.querySelectorAll('.nav-item');
    navItems.forEach(item => {
        item.addEventListener('click', () => {
            const viewTarget = item.getAttribute('data-view');
            if (viewTarget) {
                switchView(viewTarget);
                // On mobile, close sidebar after clicking
                document.querySelector('.sidebar').classList.remove('mobile-open');
            }
        });
    });

    // Mobile sidebar toggle
    const toggleBtn = document.getElementById('sidebarToggleBtn');
    if (toggleBtn) {
        toggleBtn.addEventListener('click', () => {
            document.querySelector('.sidebar').classList.toggle('mobile-open');
        });
    }

    // Hash change listener
    window.addEventListener('hashchange', () => {
        const hash = window.location.hash.replace('#', '') || 'home';
        switchView(hash);
    });
}

function switchView(viewName) {
    const validViews = [
        'home', 'dashboard', 'detection', 'crop-library',
        'disease-info', 'market-analysis', 'government-schemes',
        'history', 'analytics', 'about'
    ];
    if (!validViews.includes(viewName)) viewName = 'home';

    currentView = viewName;
    window.location.hash = viewName;

    // Update active nav item
    document.querySelectorAll('.nav-item').forEach(item => {
        if (item.getAttribute('data-view') === viewName) {
            item.classList.add('active');
        } else {
            item.classList.remove('active');
        }
    });

    // Toggle active view panel
    document.querySelectorAll('.app-view').forEach(panel => {
        if (panel.id === `view-${viewName}`) {
            panel.classList.add('active');
        } else {
            panel.classList.remove('active');
        }
    });

    // Update breadcrumb
    const breadcrumb = document.getElementById('currentBreadcrumb');
    if (breadcrumb) {
        breadcrumb.textContent = formatViewTitle(viewName);
    }

    // Scroll to top
    window.scrollTo({ top: 0, behavior: 'smooth' });

    // Trigger lazy loading per section
    if (viewName === 'dashboard' || viewName === 'analytics') {
        loadAnalyticsData();
    } else if (viewName === 'crop-library') {
        loadCrops();
    } else if (viewName === 'disease-info') {
        loadDiseases();
    } else if (viewName === 'market-analysis') {
        loadMarketData();
    } else if (viewName === 'government-schemes') {
        loadSchemes();
    } else if (viewName === 'history') {
        loadHistory();
    }
}

function formatViewTitle(viewName) {
    const map = {
        'home': 'Home',
        'dashboard': 'Analytics Dashboard',
        'detection': 'AI Crop Disease Detection',
        'crop-library': 'Crop Library',
        'disease-info': 'Disease Encyclopedia',
        'market-analysis': 'Market Analysis & Mandi Prices',
        'government-schemes': 'Government Support Schemes',
        'history': 'Prediction History',
        'analytics': 'Advanced Agricultural Analytics',
        'about': 'About AI Crop Doctor'
    };
    return map[viewName] || 'Dashboard';
}

// ==================== 2. LEAF IMAGE UPLOAD & PREDICTION ====================
function setupDropzone() {
    const dropzone = document.getElementById('dropzone');
    const fileInput = document.getElementById('leafFileInput');
    const previewContainer = document.getElementById('previewContainer');
    const previewImage = document.getElementById('previewImage');
    const removeBtn = document.getElementById('removeImageBtn');
    const analyzeBtn = document.getElementById('analyzeBtn');

    if (!dropzone || !fileInput) return;

    dropzone.addEventListener('click', (e) => {
        if (e.target.closest('.preview-overlay-actions')) return;
        fileInput.click();
    });

    ['dragenter', 'dragover'].forEach(eventName => {
        dropzone.addEventListener(eventName, (e) => {
            e.preventDefault();
            e.stopPropagation();
            dropzone.classList.add('dragover');
        });
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropzone.addEventListener(eventName, (e) => {
            e.preventDefault();
            e.stopPropagation();
            dropzone.classList.remove('dragover');
        });
    });

    dropzone.addEventListener('drop', (e) => {
        const files = e.dataTransfer.files;
        if (files && files.length > 0) {
            handleFileSelect(files[0]);
        }
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files && e.target.files.length > 0) {
            handleFileSelect(e.target.files[0]);
        }
    });

    if (removeBtn) {
        removeBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            clearSelectedImage();
        });
    }

    if (analyzeBtn) {
        analyzeBtn.addEventListener('click', () => {
            triggerPrediction();
        });
    }

    // Sample Leaf Buttons
    document.querySelectorAll('.sample-chip').forEach(chip => {
        chip.addEventListener('click', () => {
            const sampleKey = chip.getAttribute('data-sample');
            loadSampleLeaf(sampleKey);
        });
    });
}

function handleFileSelect(file) {
    // Validate file type
    const validTypes = ['image/jpeg', 'image/png', 'image/webp'];
    if (!validTypes.includes(file.type)) {
        alert('Invalid file type! Please upload a JPG, PNG, or WebP image.');
        return;
    }

    // Validate size (max 10MB)
    if (file.size > 10 * 1024 * 1024) {
        alert('File size too large! Please upload an image under 10MB.');
        return;
    }

    selectedFile = file;
    currentSampleKey = null;

    const reader = new FileReader();
    reader.onload = (e) => {
        const previewImage = document.getElementById('previewImage');
        const previewContainer = document.getElementById('previewContainer');
        const dropzonePrompt = document.getElementById('dropzonePrompt');
        const analyzeBtn = document.getElementById('analyzeBtn');

        previewImage.src = e.target.result;
        previewContainer.style.display = 'block';
        dropzonePrompt.style.display = 'none';
        analyzeBtn.disabled = false;
    };
    reader.readAsDataURL(file);
}

function loadSampleLeaf(sampleKey) {
    currentSampleKey = sampleKey;
    selectedFile = null;

    const sampleImages = {
        'tomato_early_blight': '/static/samples/sample_tomato_early_blight.jpg',
        'healthy_leaf': '/static/samples/sample_healthy_leaf.jpg'
    };

    const imgUrl = sampleImages[sampleKey] || sampleImages['tomato_early_blight'];

    const previewImage = document.getElementById('previewImage');
    const previewContainer = document.getElementById('previewContainer');
    const dropzonePrompt = document.getElementById('dropzonePrompt');
    const analyzeBtn = document.getElementById('analyzeBtn');

    previewImage.src = imgUrl;
    previewContainer.style.display = 'block';
    dropzonePrompt.style.display = 'none';
    analyzeBtn.disabled = false;

    // Optional quick alert
    console.log(`Loaded sample leaf: ${sampleKey}`);
}

function clearSelectedImage() {
    selectedFile = null;
    currentSampleKey = null;

    const fileInput = document.getElementById('leafFileInput');
    if (fileInput) fileInput.value = '';

    const previewContainer = document.getElementById('previewContainer');
    const dropzonePrompt = document.getElementById('dropzonePrompt');
    const analyzeBtn = document.getElementById('analyzeBtn');

    if (previewContainer) previewContainer.style.display = 'none';
    if (dropzonePrompt) dropzonePrompt.style.display = 'block';
    if (analyzeBtn) analyzeBtn.disabled = true;
}

async function triggerPrediction() {
    if (!selectedFile && !currentSampleKey) {
        alert('Please select or upload a leaf image first!');
        return;
    }

    const analyzeBtn = document.getElementById('analyzeBtn');
    const scanningState = document.getElementById('scanningState');
    const resultActive = document.getElementById('resultCardActive');
    const resultEmpty = document.getElementById('resultCardEmpty');

    analyzeBtn.disabled = true;
    scanningState.style.display = 'block';
    resultEmpty.style.display = 'none';
    resultActive.style.display = 'none';

    try {
        let response;
        if (currentSampleKey) {
            // Predict sample
            response = await fetch('/api/predict-sample', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ sample_key: currentSampleKey })
            });
        } else {
            // Predict user uploaded file
            const formData = new FormData();
            formData.append('file', selectedFile);

            response = await fetch('/api/predict', {
                method: 'POST',
                body: formData
            });
        }

        const data = await response.json();
        scanningState.style.display = 'none';
        analyzeBtn.disabled = false;

        if (!data.success) {
            alert('Analysis Error: ' + (data.error || 'Failed to analyze leaf image.'));
            resultEmpty.style.display = 'block';
            return;
        }

        // Render diagnosis result
        renderPredictionResult(data);

    } catch (err) {
        console.error('Prediction request error:', err);
        scanningState.style.display = 'none';
        analyzeBtn.disabled = false;
        resultEmpty.style.display = 'block';
        alert('Server communication error during diagnosis. Please ensure server is running.');
    }
}

function renderPredictionResult(data) {
    const resultActive = document.getElementById('resultCardActive');
    const resultEmpty = document.getElementById('resultCardEmpty');

    resultEmpty.style.display = 'none';
    resultActive.style.display = 'flex';

    // Populate Fields
    document.getElementById('resCropName').textContent = data.crop;
    document.getElementById('resDiseaseName').textContent = data.disease;
    
    // Status Badge
    const statusBadge = document.getElementById('resStatusBadge');
    if (data.status.includes('Healthy')) {
        statusBadge.className = 'badge-status healthy';
        statusBadge.innerHTML = '<i class="fa-solid fa-circle-check"></i> Healthy Leaf';
    } else {
        statusBadge.className = 'badge-status diseased';
        statusBadge.innerHTML = '<i class="fa-solid fa-triangle-exclamation"></i> Disease Detected';
    }

    // Severity Badge
    const sevBadge = document.getElementById('resSeverityBadge');
    const sev = (data.severity || 'Moderate').toLowerCase();
    sevBadge.className = `badge-severity ${sev}`;
    sevBadge.textContent = `Severity: ${data.severity}`;

    // Confidence
    document.getElementById('resConfidenceVal').textContent = `${data.confidence}%`;
    const confBar = document.getElementById('resConfidenceBar');
    confBar.style.width = '0%';
    setTimeout(() => {
        confBar.style.width = `${data.confidence}%`;
    }, 100);

    // Populate 5 Tabs
    const details = data.details || {};
    document.getElementById('tabDesc').innerHTML = `
        <h5><i class="fa-solid fa-microscope text-primary"></i> Pathogen & Biology</h5>
        <p><strong>Pathogen:</strong> ${details.pathogen || 'N/A'}</p>
        <h5 style="margin-top:16px;"><i class="fa-solid fa-eye text-primary"></i> Diagnostic Symptoms</h5>
        <p>${details.symptoms || 'Visible leaf lesions or fungal spotting.'}</p>
        <h5 style="margin-top:16px;"><i class="fa-solid fa-cloud-sun-rain text-primary"></i> Favorable Causes</h5>
        <p>${details.causes || 'High ambient humidity, moisture, and temperature fluctuations.'}</p>
    `;

    document.getElementById('tabTreatment').innerHTML = `
        <h5><i class="fa-solid fa-kit-medical text-primary"></i> Recommended Chemical & Scientific Treatment</h5>
        <p>${details.treatment || 'Apply targeted fungicides according to agricultural safety guidelines.'}</p>
        <ul class="tab-list">
            <li><i class="fa-solid fa-check"></i> Always follow recommended dosage per spray acre.</li>
            <li><i class="fa-solid fa-check"></i> Spray during calm morning or late evening hours to avoid drift.</li>
        </ul>
    `;

    document.getElementById('tabPrevention').innerHTML = `
        <h5><i class="fa-solid fa-shield-halved text-primary"></i> Cultural & Preventative Practices</h5>
        <p>${details.prevention || 'Maintain clean field hygiene and avoid overhead sprinkler splash.'}</p>
        <ul class="tab-list">
            <li><i class="fa-solid fa-circle-check"></i> Rotate with non-susceptible crops every 2-3 seasons.</li>
            <li><i class="fa-solid fa-circle-check"></i> Ensure drip irrigation to keep foliage dry.</li>
        </ul>
    `;

    document.getElementById('tabRemedies').innerHTML = `
        <h5><i class="fa-solid fa-leaf text-primary"></i> Local & Organic Remedies</h5>
        <p>${details.local_remedies || 'Neem oil spray (0.5%) or baking soda spray (5g/L).'}</p>
    `;

    document.getElementById('tabCost').innerHTML = `
        <h5><i class="fa-solid fa-coins text-primary"></i> Cost-Effective Solutions</h5>
        <p>${details.cost_effective || 'Sanitation pruning and proper airflow reduce chemical costs drastically.'}</p>
        <h5 style="margin-top:16px;"><i class="fa-solid fa-seedling text-primary"></i> Fertilizer & Soil Nutrition</h5>
        <p>${details.fertilizer || 'Balanced NPK ratio recommended.'}</p>
    `;

    // Reset to first tab
    document.querySelectorAll('.tab-btn').forEach((b, i) => {
        if (i === 0) b.classList.add('active');
        else b.classList.remove('active');
    });
    document.querySelectorAll('.tab-pane').forEach((p, i) => {
        if (i === 0) p.classList.add('active');
        else p.classList.remove('active');
    });
}

function setupTabs() {
    const tabBtns = document.querySelectorAll('.tab-btn');
    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const target = btn.getAttribute('data-tab');
            tabBtns.forEach(b => b.classList.remove('active'));
            document.querySelectorAll('.tab-pane').forEach(p => p.classList.remove('active'));

            btn.classList.add('active');
            const targetPane = document.getElementById(target);
            if (targetPane) targetPane.classList.add('active');
        });
    });
}

// ==================== 3. DASHBOARD & ANALYTICS CHARTS (CHART.JS) ====================
async function loadAnalyticsData() {
    try {
        const response = await fetch('/api/analytics');
        const result = await response.json();
        if (!result.success) return;

        const data = result.data;

        // Populate Summary Cards
        setElementText('statTotalCrops', data.total_crops);
        setElementText('statTotalDiseases', data.total_diseases);
        setElementText('statTotalPreds', data.total_predictions);
        setElementText('statHealthyCount', data.healthy_count);
        setElementText('statDiseasedCount', data.diseased_count);
        setElementText('statAvgConf', `${data.avg_confidence}%`);

        // Render Charts
        renderDashboardCharts(data);

    } catch (err) {
        console.error('Error loading analytics:', err);
    }
}

function renderDashboardCharts(data) {
    // 1. Crop Distribution Chart
    const cropCtx = document.getElementById('chartCropDist');
    if (cropCtx) {
        destroyChart('cropDist');
        const labels = data.crop_distribution.map(d => d.crop_name);
        const counts = data.crop_distribution.map(d => d.count);

        chartInstances['cropDist'] = new Chart(cropCtx, {
            type: 'doughnut',
            data: {
                labels: labels,
                datasets: [{
                    data: counts,
                    backgroundColor: ['#10b981', '#0284c7', '#f59e0b', '#8b5cf6', '#ec4899', '#14b8a6'],
                    borderWidth: 2,
                    borderColor: '#ffffff'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { position: 'bottom', labels: { boxWidth: 12, font: { family: 'Plus Jakarta Sans', size: 12 } } }
                }
            }
        });
    }

    // 2. Healthy vs Diseased Ratio
    const healthCtx = document.getElementById('chartHealthRatio');
    if (healthCtx) {
        destroyChart('healthRatio');
        chartInstances['healthRatio'] = new Chart(healthCtx, {
            type: 'pie',
            data: {
                labels: ['Healthy Crops', 'Disease Detected'],
                datasets: [{
                    data: [data.healthy_count, data.diseased_count],
                    backgroundColor: ['#10b981', '#ef4444'],
                    borderWidth: 2,
                    borderColor: '#ffffff'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { position: 'bottom', labels: { boxWidth: 12 } }
                }
            }
        });
    }

    // 3. Top Diseases Frequency
    const diseaseCtx = document.getElementById('chartDiseaseFreq');
    if (diseaseCtx) {
        destroyChart('diseaseFreq');
        const labels = data.disease_distribution.map(d => d.disease_name.replace(' — ', '\n'));
        const counts = data.disease_distribution.map(d => d.count);

        chartInstances['diseaseFreq'] = new Chart(diseaseCtx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Detections',
                    data: counts,
                    backgroundColor: '#059669',
                    borderRadius: 6
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                indexAxis: 'y',
                scales: {
                    x: { beginAtZero: true, grid: { color: '#f1f5f9' } },
                    y: { grid: { display: false } }
                },
                plugins: { legend: { display: false } }
            }
        });
    }

    // 4. Monthly Trend Chart
    const trendCtx = document.getElementById('chartMonthlyTrend');
    if (trendCtx) {
        destroyChart('monthlyTrend');
        const labels = data.monthly_trend.map(d => d.month);
        const counts = data.monthly_trend.map(d => d.count);

        chartInstances['monthlyTrend'] = new Chart(trendCtx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Scan Volume',
                    data: counts,
                    borderColor: '#10b981',
                    backgroundColor: 'rgba(16, 185, 129, 0.1)',
                    fill: true,
                    tension: 0.35,
                    borderWidth: 3,
                    pointBackgroundColor: '#10b981',
                    pointRadius: 5
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: { beginAtZero: true, grid: { color: '#f1f5f9' } },
                    x: { grid: { color: '#f1f5f9' } }
                }
            }
        });
    }
}

function destroyChart(name) {
    if (chartInstances[name]) {
        chartInstances[name].destroy();
        delete chartInstances[name];
    }
}

// ==================== 4. CROP LIBRARY ====================
async function loadCrops() {
    const search = document.getElementById('cropSearchInput')?.value || '';
    const category = document.getElementById('cropCategoryFilter')?.value || 'All';

    try {
        const response = await fetch(`/api/crops?search=${encodeURIComponent(search)}&category=${encodeURIComponent(category)}`);
        const result = await response.json();
        if (!result.success) return;

        const grid = document.getElementById('cropsCatalogGrid');
        if (!grid) return;

        grid.innerHTML = result.crops.map(crop => `
            <div class="catalog-card">
                <span class="catalog-badge-category">${crop.category}</span>
                <h4>${crop.name}</h4>
                <div class="catalog-scientific">${crop.scientific_name || ''}</div>
                <p>${crop.description}</p>
                <div class="catalog-meta-list">
                    <div><strong>Season:</strong> ${crop.growing_season}</div>
                    <div><strong>Optimal Temp:</strong> ${crop.optimal_temp}</div>
                    <div><strong>Common Diseases:</strong> ${crop.common_diseases}</div>
                </div>
            </div>
        `).join('');

    } catch (err) {
        console.error('Error fetching crops:', err);
    }
}

// ==================== 5. DISEASE INFORMATION ====================
async function loadDiseases() {
    const search = document.getElementById('diseaseSearchInput')?.value || '';
    const crop = document.getElementById('diseaseCropFilter')?.value || 'All';

    try {
        const response = await fetch(`/api/diseases?search=${encodeURIComponent(search)}&crop=${encodeURIComponent(crop)}`);
        const result = await response.json();
        if (!result.success) return;

        const grid = document.getElementById('diseaseCatalogGrid');
        if (!grid) return;

        grid.innerHTML = result.diseases.map(d => {
            const isHealthy = d.disease_name.toLowerCase().includes('healthy');
            const badgeClass = isHealthy ? 'badge-severity none' : `badge-severity ${d.severity.toLowerCase()}`;
            return `
                <div class="catalog-card">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                        <span class="catalog-badge-category">${d.crop_name}</span>
                        <span class="${badgeClass}">${d.severity}</span>
                    </div>
                    <h4>${d.clean_name}</h4>
                    <div class="catalog-scientific">${d.pathogen || 'Fungal Pathogen'}</div>
                    <p><strong>Symptoms:</strong> ${d.symptoms}</p>
                    <div class="catalog-meta-list" style="margin-top:10px;">
                        <div><strong>Recommended Treatment:</strong> ${d.treatment}</div>
                        <div><strong>Organic Remedy:</strong> ${d.local_remedies}</div>
                    </div>
                </div>
            `;
        }).join('');

    } catch (err) {
        console.error('Error loading diseases:', err);
    }
}

// ==================== 6. MARKET ANALYSIS & MANDI PRICES ====================
async function loadMarketData() {
    try {
        const response = await fetch('/api/market');
        const result = await response.json();
        if (!result.success) return;

        const tbody = document.getElementById('marketTableBody');
        if (tbody) {
            tbody.innerHTML = result.prices.map(p => {
                const trendClass = p.price_trend === 'Up' ? 'trend-pill up' : (p.price_trend === 'Down' ? 'trend-pill down' : 'trend-pill stable');
                const trendIcon = p.price_trend === 'Up' ? 'fa-arrow-trend-up' : (p.price_trend === 'Down' ? 'fa-arrow-trend-down' : 'fa-minus');

                return `
                    <tr>
                        <td><strong>${p.crop_name}</strong></td>
                        <td>${p.mandi_name}</td>
                        <td>${p.state}</td>
                        <td><strong>₹${p.modal_price.toFixed(0)}</strong></td>
                        <td>₹${p.min_price.toFixed(0)} – ₹${p.max_price.toFixed(0)}</td>
                        <td><span class="${trendClass}"><i class="fa-solid ${trendIcon}"></i> ${p.price_trend}</span></td>
                        <td><span class="catalog-badge-category" style="margin:0;">${p.demand_level}</span></td>
                        <td><small class="text-muted">${p.last_updated}</small></td>
                    </tr>
                `;
            }).join('');
        }

        // Render Market Price Comparison Chart
        renderMarketChart(result.prices);

    } catch (err) {
        console.error('Error loading market data:', err);
    }
}

function renderMarketChart(prices) {
    const ctx = document.getElementById('chartMarketPrices');
    if (!ctx) return;

    destroyChart('marketPrices');

    // Aggregate average modal price by crop
    const cropAverages = {};
    prices.forEach(p => {
        if (!cropAverages[p.crop_name]) cropAverages[p.crop_name] = [];
        cropAverages[p.crop_name].push(p.modal_price);
    });

    const labels = Object.keys(cropAverages);
    const avgPrices = labels.map(c => {
        const arr = cropAverages[c];
        return Math.round(arr.reduce((a, b) => a + b, 0) / arr.length);
    });

    chartInstances['marketPrices'] = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Average Mandi Price (₹ / Quintal)',
                data: avgPrices,
                backgroundColor: '#10b981',
                borderRadius: 8
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: { beginAtZero: true, grid: { color: '#f1f5f9' }, title: { display: true, text: 'Price (₹/qtl)' } },
                x: { grid: { display: false } }
            }
        }
    });
}

// ==================== 7. GOVERNMENT SCHEMES ====================
async function loadSchemes() {
    try {
        const response = await fetch('/api/schemes');
        const result = await response.json();
        if (!result.success) return;

        const grid = document.getElementById('schemesGrid');
        if (!grid) return;

        grid.innerHTML = result.schemes.map(s => `
            <div class="scheme-card">
                <span class="catalog-badge-category">${s.category}</span>
                <h4>${s.title}</h4>
                <div class="scheme-detail-item">
                    <strong>Beneficiaries:</strong> ${s.target_beneficiaries}
                </div>
                <div class="scheme-detail-item">
                    <strong>Eligibility:</strong> ${s.eligibility}
                </div>
                <div class="scheme-detail-item">
                    <strong>Key Benefits:</strong> ${s.benefits}
                </div>
                <div class="scheme-action-btn">
                    <a href="${s.application_url}" target="_blank" rel="noopener noreferrer" class="btn-external-scheme">
                        Official Portal <i class="fa-solid fa-arrow-up-right-from-square"></i>
                    </a>
                </div>
            </div>
        `).join('');

    } catch (err) {
        console.error('Error loading schemes:', err);
    }
}

// ==================== 8. PREDICTION HISTORY ====================
async function loadHistory() {
    try {
        const response = await fetch('/api/history');
        const result = await response.json();
        if (!result.success) return;

        const tbody = document.getElementById('historyTableBody');
        if (!tbody) return;

        if (result.records.length === 0) {
            tbody.innerHTML = `<tr><td colspan="8" style="text-align:center; padding:30px; color:#94a3b8;">No prediction history yet. Run a scan to see records!</td></tr>`;
            return;
        }

        tbody.innerHTML = result.records.map(r => {
            const isHealthy = r.status.toLowerCase().includes('healthy');
            const statusClass = isHealthy ? 'badge-status healthy' : 'badge-status diseased';
            const statusIcon = isHealthy ? 'fa-circle-check' : 'fa-triangle-exclamation';

            return `
                <tr id="history-row-${r.id}">
                    <td><strong>#${r.id}</strong></td>
                    <td>
                        <img src="${r.image_path}" class="history-thumbnail" alt="Leaf" onerror="this.src='/static/images/hero_banner.jpg'">
                    </td>
                    <td><strong>${r.crop_name}</strong></td>
                    <td>${r.disease_name}</td>
                    <td><strong>${r.confidence}%</strong></td>
                    <td><span class="${statusClass}"><i class="fa-solid ${statusIcon}"></i> ${r.status}</span></td>
                    <td><small>${r.created_at}</small></td>
                    <td>
                        <button class="history-action-btn" onclick="deleteHistoryRecord(${r.id})" title="Delete Record">
                            <i class="fa-solid fa-trash"></i>
                        </button>
                    </td>
                </tr>
            `;
        }).join('');

    } catch (err) {
        console.error('Error loading history:', err);
    }
}

async function deleteHistoryRecord(id) {
    if (!confirm(`Delete prediction record #${id}?`)) return;

    try {
        const response = await fetch(`/api/history/${id}`, { method: 'DELETE' });
        const result = await response.json();
        if (result.success) {
            const row = document.getElementById(`history-row-${id}`);
            if (row) row.remove();
            // Refresh analytics if in view
            loadAnalyticsData();
        } else {
            alert('Failed to delete history record.');
        }
    } catch (err) {
        console.error('Error deleting record:', err);
    }
}

function exportHistoryCSV() {
    fetch('/api/history')
        .then(res => res.json())
        .then(data => {
            if (!data.success || !data.records.length) {
                alert('No history records to export.');
                return;
            }
            const headers = ['ID', 'Crop', 'Disease', 'Confidence', 'Status', 'Severity', 'Date'];
            const rows = data.records.map(r => [
                r.id,
                `"${r.crop_name}"`,
                `"${r.disease_name}"`,
                r.confidence,
                `"${r.status}"`,
                `"${r.severity}"`,
                `"${r.created_at}"`
            ]);
            const csvContent = 'data:text/csv;charset=utf-8,' + [headers.join(','), ...rows.map(e => e.join(','))].join('\n');
            const encodedUri = encodeURI(csvContent);
            const link = document.createElement('a');
            link.setAttribute('href', encodedUri);
            link.setAttribute('download', `crop_doctor_predictions_${new Date().toISOString().slice(0,10)}.csv`);
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
        });
}

// ==================== 9. AI CHAT ASSISTANT (Dr. Crop) ====================
function setupAssistant() {
    const modal = document.getElementById('assistantModal');
    const triggerFloating = document.getElementById('floatingAssistantBtn');
    const triggerSidebar = document.getElementById('sidebarAssistantBtn');
    const closeBtn = document.getElementById('closeAssistantBtn');
    const sendBtn = document.getElementById('assistantSendBtn');
    const input = document.getElementById('assistantInput');

    const toggleModal = () => {
        modal.classList.toggle('active');
        if (modal.classList.contains('active')) {
            input.focus();
        }
    };

    if (triggerFloating) triggerFloating.addEventListener('click', toggleModal);
    if (triggerSidebar) triggerSidebar.addEventListener('click', toggleModal);
    if (closeBtn) closeBtn.addEventListener('click', toggleModal);

    const handleSend = async () => {
        const text = input.value.trim();
        if (!text) return;

        appendChatMessage('user', text);
        input.value = '';

        // Add thinking bot message
        const thinkingId = appendChatMessage('bot', '<em>Dr. Crop is analyzing your question...</em>');

        try {
            const response = await fetch('/api/assistant', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message: text })
            });
            const data = await response.json();
            updateChatMessage(thinkingId, formatBotReply(data.reply));
        } catch (err) {
            updateChatMessage(thinkingId, 'Sorry, I am unable to connect to the agricultural knowledge base right now.');
        }
    };

    if (sendBtn) sendBtn.addEventListener('click', handleSend);
    if (input) {
        input.addEventListener('keydown', (e) => {
            if (e.key === 'Enter') handleSend();
        });
    }

    // Assistant suggestion chips
    document.querySelectorAll('.suggestion-chip').forEach(chip => {
        chip.addEventListener('click', () => {
            const prompt = chip.getAttribute('data-prompt');
            if (input) {
                input.value = prompt;
                handleSend();
            }
        });
    });
}

function appendChatMessage(sender, text) {
    const body = document.getElementById('assistantBody');
    if (!body) return;

    const id = 'msg-' + Date.now() + '-' + Math.random().toString(36).substr(2, 4);
    const msgDiv = document.createElement('div');
    msgDiv.id = id;
    msgDiv.className = `chat-msg ${sender}`;
    msgDiv.innerHTML = text;

    body.appendChild(msgDiv);
    body.scrollTop = body.scrollHeight;
    return id;
}

function updateChatMessage(id, newHtml) {
    const msg = document.getElementById(id);
    if (msg) {
        msg.innerHTML = newHtml;
        const body = document.getElementById('assistantBody');
        if (body) body.scrollTop = body.scrollHeight;
    }
}

function formatBotReply(reply) {
    // Basic Markdown formatting for assistant text
    return reply
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>')
        .replace(/### (.*?)\n/g, '<h4 style="margin:6px 0;">$1</h4>')
        .replace(/\n\n/g, '<br><br>')
        .replace(/\n- /g, '<br>• ');
}

// ==================== 10. AUTH & LANGUAGE UTILITIES ====================
function setupAuthModal() {
    const modal = document.getElementById('authModal');
    const openBtn = document.getElementById('userProfileBtn');
    const closeBtn = document.getElementById('closeAuthBtn');
    const authForm = document.getElementById('authForm');

    if (openBtn) {
        openBtn.addEventListener('click', () => {
            modal.classList.add('active');
        });
    }

    if (closeBtn) {
        closeBtn.addEventListener('click', () => {
            modal.classList.remove('active');
        });
    }

    if (modal) {
        modal.addEventListener('click', (e) => {
            if (e.target === modal) modal.classList.remove('active');
        });
    }

    if (authForm) {
        authForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const username = document.getElementById('authUsername').value || 'Farmer';
            document.querySelector('.user-name').textContent = username;
            modal.classList.remove('active');
            alert(`Welcome back, ${username}! Authenticated successfully.`);
        });
    }
}

function setupLanguageSelector() {
    const select = document.getElementById('langSelect');
    if (!select) return;

    select.addEventListener('change', (e) => {
        const lang = e.target.value;
        const brandTag = document.querySelector('.brand-tagline');
        const heroH1 = document.querySelector('.hero-card h1');
        const heroP = document.querySelector('.hero-card p');

        if (lang === 'hi') {
            if (brandTag) brandTag.textContent = 'कृषि में कृत्रिम बुद्धिमत्ता';
            if (heroH1) heroH1.innerHTML = 'एआई क्रॉप डॉक्टर से <span>फसलों की रक्षा</span> करें';
            if (heroP) heroP.textContent = 'फसल रोगों का शीघ्र पता लगाएं और कृत्रिम बुद्धिमत्ता का उपयोग करके सटीक उपचार प्राप्त करें।';
        } else if (lang === 'es') {
            if (brandTag) brandTag.textContent = 'Agricultura Inteligente con IA';
            if (heroH1) heroH1.innerHTML = 'Proteja sus cultivos con <span>AI Crop Doctor</span>';
            if (heroP) heroP.textContent = 'Detecte enfermedades temprano y reciba orientación agronómica inteligente.';
        } else {
            if (brandTag) brandTag.textContent = 'Smart Agriculture Through AI';
            if (heroH1) heroH1.innerHTML = 'Protect Your Crops with <span>AI Crop Doctor</span>';
            if (heroP) heroP.textContent = 'Detect crop diseases early, understand plant health and get intelligent agricultural guidance using Artificial Intelligence.';
        }
    });
}

function setElementText(id, text) {
    const el = document.getElementById(id);
    if (el) el.textContent = text;
}
