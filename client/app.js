const state = {
    token: localStorage.getItem('recharge_token') || null,
    user: JSON.parse(localStorage.getItem('recharge_user')) || null,
    currentPage: 'home',
    connections: [],
    stats: {
        active: 0,
        expiring: 0,
        expired: 0,
        monthlyAmount: 0
    }
};

// Use relative URL for API since the server serves the static files
const API_URL = '/api';

// Initialize App
document.addEventListener('DOMContentLoaded', () => {
    initApp();
});

function initApp() {
    if (state.token) {
        showView('dashboard-view');
        updateUserInfo();
        renderPage('home');
    } else {
        showView('login-view');
    }
    setupEventListeners();
    lucide.createIcons();
}

function setupEventListeners() {
    const loginForm = document.getElementById('login-form');
    if (loginForm) {
        // Remove existing listener if any and add new
        loginForm.onsubmit = handleLogin;
    }

    document.querySelectorAll('.nav-links li').forEach(item => {
        item.onclick = (e) => {
            const page = e.currentTarget.getAttribute('data-page');
            document.querySelectorAll('.nav-links li').forEach(li => li.classList.remove('active'));
            e.currentTarget.classList.add('active');
            renderPage(page);
        };
    });

    const logoutBtn = document.getElementById('logout-btn');
    if (logoutBtn) logoutBtn.onclick = handleLogout;

    const exportExcelBtn = document.getElementById('export-excel-btn');
    if (exportExcelBtn) {
        exportExcelBtn.onclick = () => {
            window.open(`${API_URL}/export/excel?token=${state.token}`, '_blank');
        };
    }

    const exportPdfBtn = document.getElementById('export-pdf-btn');
    if (exportPdfBtn) {
        exportPdfBtn.onclick = () => {
            window.open(`${API_URL}/export/pdf?token=${state.token}`, '_blank');
        };
    }
}

function showView(viewId) {
    document.querySelectorAll('.view').forEach(v => v.classList.add('hidden'));
    document.getElementById(viewId).classList.remove('hidden');
}

async function handleLogin(e) {
    if (e) e.preventDefault();
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    const errorEl = document.getElementById('login-error');
    const submitBtn = e.target.querySelector('button[type="submit"]');

    try {
        submitBtn.disabled = true;
        submitBtn.innerHTML = 'Connecting...';

        const response = await fetch(`${API_URL}/auth/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, password })
        });

        const data = await response.json();

        if (response.ok) {
            state.token = data.access_token;
            state.user = { username: data.username, role: data.role };
            localStorage.setItem('recharge_token', data.access_token);
            localStorage.setItem('recharge_user', JSON.stringify(state.user));

            errorEl.classList.add('hidden');
            showView('dashboard-view');
            updateUserInfo();
            renderPage('home');
        } else {
            errorEl.textContent = data.msg || 'Authentication failed';
            errorEl.classList.remove('hidden');
        }
    } catch (err) {
        errorEl.textContent = 'Server connection error. Is the server running?';
        errorEl.classList.remove('hidden');
    } finally {
        submitBtn.disabled = false;
        submitBtn.innerHTML = '<span>Access System</span> <i data-lucide="chevron-right"></i>';
        lucide.createIcons();
    }
}

function handleLogout() {
    state.token = null;
    state.user = null;
    localStorage.removeItem('recharge_token');
    localStorage.removeItem('recharge_user');
    showView('login-view');
}

function updateUserInfo() {
    if (state.user) {
        document.getElementById('display-name').textContent = state.user.username;
        document.getElementById('display-role').textContent = state.user.role === 'Admin' ? 'Administrator' : 'IT Specialist';
        document.querySelector('.avatar').textContent = state.user.username.substring(0, 2).toUpperCase();
    }
}

function renderPage(page) {
    state.currentPage = page;
    const content = document.getElementById('page-content');
    const title = document.getElementById('page-title');

    switch (page) {
        case 'home':
            title.textContent = 'Dashboard Overview';
            content.innerHTML = renderDashboard();
            fetchDashboardStats();
            break;
        case 'entry':
            title.textContent = 'New Data Entry';
            content.innerHTML = renderDataEntry();
            setupEntryFormListeners();
            break;
        case 'connections':
            title.textContent = 'Connection Management';
            content.innerHTML = renderConnections();
            fetchConnections();
            break;
        case 'history':
            title.textContent = 'System Audit Logs';
            content.innerHTML = renderAuditLogs();
            fetchAuditLogs();
            break;
        default:
            content.innerHTML = '<h3>Page Not Found</h3>';
    }
    lucide.createIcons();
}

async function fetchDashboardStats() {
    try {
        const res = await fetch(`${API_URL}/connections/stats`, {
            headers: { 'Authorization': `Bearer ${state.token}` }
        });
        if (res.ok) {
            state.stats = await res.json();
            const content = document.getElementById('page-content');
            if (state.currentPage === 'home') {
                content.innerHTML = renderDashboard();
            }
            document.getElementById('alert-count').textContent = state.stats.expiring + state.stats.expired;
            lucide.createIcons();
        } else if (res.status === 401) {
            handleLogout();
        }
    } catch (err) { console.error(err); }
}

async function fetchConnections() {
    try {
        const res = await fetch(`${API_URL}/connections/`, {
            headers: { 'Authorization': `Bearer ${state.token}` }
        });
        if (res.ok) {
            state.connections = await res.json();
            renderConnectionsTable(state.connections);
            setupSearchListeners();
        } else if (res.status === 401) {
            handleLogout();
        }
    } catch (err) { console.error(err); }
}

function renderDashboard() {
    return `
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-icon active"><i data-lucide="shield-check"></i></div>
                <div class="stat-info"><span class="label">Total Active</span><span class="value">${state.stats.active}</span></div>
            </div>
            <div class="stat-card">
                <div class="stat-icon expiring"><i data-lucide="clock"></i></div>
                <div class="stat-info"><span class="label">Expiring (10 Days)</span><span class="value">${state.stats.expiring}</span></div>
            </div>
            <div class="stat-card">
                <div class="stat-icon expired"><i data-lucide="alert-triangle"></i></div>
                <div class="stat-info"><span class="label">Expired</span><span class="value">${state.stats.expired}</span></div>
            </div>
            <div class="stat-card">
                <div class="stat-icon amount"><i data-lucide="banknote"></i></div>
                <div class="stat-info"><span class="label">Monthly Total</span><span class="value">₹${state.stats.monthlyAmount}</span></div>
            </div>
        </div>
    `;
}

function renderDataEntry() {
    return `
        <div class="card p-32">
            <form id="data-entry-form" class="grid-form">
                <div class="form-row">
                    <div class="form-group"><label>Checkpoint Name</label><input type="text" name="checkpoint_name" required placeholder="e.g. Checkpoint Alpha"></div>
                    <div class="form-group"><label>Cluster</label><input type="text" name="cluster" required placeholder="e.g. North Region"></div>
                </div>
                <div class="form-row">
                    <div class="form-group"><label>Location</label><input type="text" name="location" required placeholder="e.g. Sector 7"></div>
                    <div class="form-group"><label>Connection Name</label><input type="text" name="connection_name" required placeholder="e.g. Fiber Link A"></div>
                </div>
                <div class="form-row">
                    <div class="form-group"><label>Recharge Amount (₹)</label><input type="number" name="recharge_amount" required placeholder="0.00"></div>
                    <div class="form-group"><label>Last Recharge Date</label><input type="date" name="last_recharge_date" id="last_recharge_date" required></div>
                </div>
                <div class="form-row">
                    <div class="form-group">
                        <label>Tenure</label>
                        <div class="tenure-input"><input type="number" name="tenure_value" id="tenure_value" value="1" required min="1"><select name="tenure_unit" id="tenure_unit"><option value="days">Days</option><option value="months" selected>Months</option></select></div>
                    </div>
                    <div class="form-group"><label>Expire Date (Auto)</label><input type="text" id="auto_expire_date" readonly class="input-readonly" placeholder="Will calculate..."></div>
                </div>
                <div class="form-actions">
                    <button type="submit" id="save-btn" class="btn-primary">Save Connection Record</button>
                    <button type="reset" class="btn-secondary">Clear</button>
                </div>
            </form>
        </div>
    `;
}

function renderConnections() {
    return `
        <div class="table-container">
            <div class="table-actions"><input type="text" id="connection-search" placeholder="Search connections..." class="search-input"></div>
            <table><thead><tr><th>Checkpoint</th><th>Connection</th><th>Amount</th><th>Expiry</th><th>Status</th><th>Actions</th></tr></thead><tbody id="connections-table-body"><tr><td colspan="6" style="text-align:center; padding: 40px; color: var(--text-muted);">Loading system data...</td></tr></tbody></table>
        </div>
    `;
}

function renderConnectionsTable(data) {
    const tbody = document.getElementById('connections-table-body');
    if (!tbody) return;
    if (data.length === 0) { tbody.innerHTML = '<tr><td colspan="6" style="text-align:center; padding: 40px; color: var(--text-muted);">No records found.</td></tr>'; return; }
    tbody.innerHTML = data.map(item => `
        <tr><td><strong>${item.checkpoint_name}</strong><br><small>${item.cluster} - ${item.location}</small></td><td>${item.connection_name}</td><td>₹${item.recharge_amount}</td><td>${item.expire_date}</td><td><span class="badge-status ${item.status.toLowerCase().replace(' ', '-')}">${item.status}</span></td><td><button class="btn-icon" onclick="editConnection(${item.id})"><i data-lucide="edit-2"></i></button><button class="btn-icon text-danger" onclick="deleteConnection(${item.id})"><i data-lucide="trash-2"></i></button></td></tr>
    `).join('');
    lucide.createIcons();
}

function setupEntryFormListeners() {
    const form = document.getElementById('data-entry-form');
    const lastDateInput = document.getElementById('last_recharge_date');
    const tenureValueInput = document.getElementById('tenure_value');
    const tenureUnitSelect = document.getElementById('tenure_unit');
    const expireDateInput = document.getElementById('auto_expire_date');

    const calculateExpiry = () => {
        const lastDate = lastDateInput.value;
        const tenureValue = parseInt(tenureValueInput.value);
        const tenureUnit = tenureUnitSelect.value;
        if (!lastDate || isNaN(tenureValue)) return;
        const date = new Date(lastDate);
        if (tenureUnit === 'months') date.setMonth(date.getMonth() + tenureValue);
        else date.setDate(date.getDate() + tenureValue);
        expireDateInput.value = date.toISOString().split('T')[0];
    };

    lastDateInput.addEventListener('change', calculateExpiry);
    tenureValueInput.addEventListener('input', calculateExpiry);
    tenureUnitSelect.addEventListener('change', calculateExpiry);

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const submitBtn = form.querySelector('button[type="submit"]');
        const formData = new FormData(form);
        const data = Object.fromEntries(formData.entries());
        data.expire_date = expireDateInput.value;

        if (!data.expire_date) {
            alert('Please select a date and tenure to calculate expiry.');
            return;
        }

        try {
            submitBtn.disabled = true;
            const originalText = submitBtn.innerHTML;
            submitBtn.textContent = 'Saving...';

            const res = await fetch(`${API_URL}/connections/`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${state.token}` },
                body: JSON.stringify(data)
            });

            if (res.ok) {
                alert('Connection record saved successfully!');
                renderPage('connections');
            } else {
                const errData = await res.json();
                alert('Error: ' + (errData.msg || 'Failed to save record'));
            }
        } catch (err) {
            alert('Connection error. Is the server running?');
        } finally {
            submitBtn.disabled = false;
            submitBtn.innerHTML = 'Save Connection Record';
        }
    });
}

function setupSearchListeners() {
    const searchInput = document.getElementById('connection-search');
    if (searchInput) {
        searchInput.oninput = (e) => {
            const query = e.target.value.toLowerCase();
            const filtered = state.connections.filter(c =>
                c.checkpoint_name.toLowerCase().includes(query) ||
                c.connection_name.toLowerCase().includes(query) ||
                c.cluster.toLowerCase().includes(query)
            );
            renderConnectionsTable(filtered);
        };
    }
}

// Global scope functions for onclick attributes
window.editConnection = function (id) {
    alert('Edit feature implementation: Opening editor for ID ' + id);
    // Future enhancement: Open edit modal
};

window.deleteConnection = async function (id) {
    if (!confirm('Are you sure you want to delete this connection?')) return;
    try {
        const res = await fetch(`${API_URL}/connections/${id}`, {
            method: 'DELETE',
            headers: { 'Authorization': `Bearer ${state.token}` }
        });
        if (res.ok) {
            alert('Connection deleted.');
            fetchConnections();
        }
    } catch (err) {
        alert('Could not delete connection.');
    }
};

function renderAuditLogs() {
    return `<div class="table-container"><table><thead><tr><th>Timestamp</th><th>User</th><th>Action</th><th>Details</th></tr></thead><tbody id="audit-table-body"><tr><td colspan="4" style="text-align:center; padding: 40px; color: var(--text-muted);">Loading logs...</td></tr></tbody></table></div>`;
}

async function fetchAuditLogs() {
    try {
        const res = await fetch(`${API_URL}/audit/`, {
            headers: { 'Authorization': `Bearer ${state.token}` }
        });
        if (res.ok) {
            const logs = await res.json();
            document.getElementById('audit-table-body').innerHTML = logs.map(log => `<tr><td><small>${log.timestamp}</small></td><td><strong>${log.username}</strong></td><td><span class="badge-status active">${log.action}</span></td><td>${log.details}</td></tr>`).join('');
        } else if (res.status === 401) {
            handleLogout();
        }
    } catch (err) { console.error(err); }
}
