const API_BASE = "http://127.0.0.1:8000/api/auth";

// ==========================================
// PREMIUM DESIGN THEME TOGGLE CONTROLLER
// ==========================================
const themeToggle = document.getElementById('theme-toggle');
const htmlElement = document.documentElement;

// Initialize theme state selection from historical local configuration
const currentTheme = localStorage.getItem('theme') || 'dark';
htmlElement.setAttribute('data-theme', currentTheme);

themeToggle.addEventListener('click', () => {
    let theme = htmlElement.getAttribute('data-theme');
    let newTheme = theme === 'light' ? 'dark' : 'light';
    
    htmlElement.setAttribute('data-theme', newTheme);
    localStorage.setItem('theme', newTheme);
});

// ==========================================
// VIEW NAVIGATION CONTROLLER
// ==========================================
function switchView(viewId) {
    document.querySelectorAll('.view').forEach(view => {
        view.classList.remove('active');
    });
    
    const targetView = document.getElementById(viewId);
    if (targetView) {
        targetView.classList.add('active');
    }
}

function toggleStudentFields() {
    const role = document.getElementById('reg-role').value;
    const studentFields = document.getElementById('student-fields');
    if (role === 'LECTURER') {
        studentFields.classList.add('hidden');
    } else {
        studentFields.classList.remove('hidden');
    }
}

// ==========================================
// BACKEND SECURITY REGISTRATION ROUTINE
// ==========================================
document.getElementById('register-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const errorDiv = document.getElementById('register-error');
    const successDiv = document.getElementById('register-success');
    
    errorDiv.classList.add('hidden');
    successDiv.classList.add('hidden');

    const payload = {
        full_name: document.getElementById('reg-name').value,
        username: document.getElementById('reg-username').value,
        email: document.getElementById('reg-email').value,
        password: document.getElementById('reg-password').value,
        role: document.getElementById('reg-role').value,
        matric_number: document.getElementById('reg-matric').value || null,
        department: document.getElementById('reg-dept').value || null
    };

    try {
        const response = await fetch(`${API_BASE}/register/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (response.ok) {
            successDiv.textContent = "Identity node provisioned successfully. Routing to gateway...";
            successDiv.classList.remove('hidden');
            setTimeout(() => {
                switchView('login-view');
                document.getElementById('register-form').reset();
                successDiv.classList.add('hidden');
            }, 2500);
        } else {
            // Clean extraction of nested error text configurations from Django REST validations
            errorDiv.textContent = Object.values(data).flat().join(' ');
            errorDiv.classList.remove('hidden');
        }
    } catch (err) {
        errorDiv.textContent = "Core communications failure. Verify local Django server execution state.";
        errorDiv.classList.remove('hidden');
    }
});

// ==========================================
// BACKEND SECURE AUTHORIZATION ROUTINE
// ==========================================
document.getElementById('login-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const errorDiv = document.getElementById('login-error');
    errorDiv.classList.add('hidden');

    const payload = {
        email: document.getElementById('login-email').value,
        password: document.getElementById('login-password').value
    };

    try {
        const response = await fetch(`${API_BASE}/login/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (response.ok) {
            alert(`[SECURE VAULT] Verification success.\nToken: ${data.token}\nAssigned Layer: ${data.role}`);
            localStorage.setItem('user_token', data.token);
            localStorage.setItem('user_role', data.role);
        } else {
            errorDiv.textContent = data.error || "Authentication rejected. Invalid credentials.";
            errorDiv.classList.remove('hidden');
        }
    } catch (err) {
        errorDiv.textContent = "Core communications failure. Verify local Django server execution state.";
        errorDiv.classList.remove('hidden');
    }
});