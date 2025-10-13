/* ===== eHospitality - Interactive JavaScript Features ===== */

// ===== Global Variables =====
let currentUser = null;
let notifications = [];
let isOnline = navigator.onLine;

// ===== DOM Content Loaded =====
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
    setupEventListeners();
    setupAnimations();
    setupNotifications();
    setupFormValidation();
    setupTableInteractions();
    setupResponsiveFeatures();
});

// ===== Initialize Application =====
function initializeApp() {
    console.log('🏥 eHospitality - Initializing Application');
    
    // Check online status
    updateOnlineStatus();
    
    // Initialize tooltips
    initializeTooltips();
    
    // Initialize modals
    initializeModals();
    
    // Setup smooth scrolling
    setupSmoothScrolling();
    
    // Initialize charts if present
    initializeCharts();
    
}

// ===== Event Listeners =====
function setupEventListeners() {
    // Navbar scroll effect
    window.addEventListener('scroll', handleNavbarScroll);
    
    // Online/offline status
    window.addEventListener('online', () => {
        isOnline = true;
        showNotification('Connection restored', 'success');
    });
    
    window.addEventListener('offline', () => {
        isOnline = false;
        showNotification('Connection lost', 'warning');
    });
    
    // Form submissions
    document.addEventListener('submit', handleFormSubmission);
    
    // Button clicks
    document.addEventListener('click', handleButtonClicks);
    
    // Keyboard shortcuts
    document.addEventListener('keydown', handleKeyboardShortcuts);
}

// ===== Navbar Scroll Effect =====
function handleNavbarScroll() {
    const navbar = document.querySelector('.navbar');
    if (navbar) {
        if (window.scrollY > 50) {
            navbar.classList.add('navbar-scrolled');
            navbar.style.background = 'rgba(44, 90, 160, 0.95)';
            navbar.style.backdropFilter = 'blur(10px)';
        } else {
            navbar.classList.remove('navbar-scrolled');
            navbar.style.background = '';
            navbar.style.backdropFilter = '';
        }
    }
}

// ===== Animations =====
function setupAnimations() {
    // Intersection Observer for scroll animations
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('animate-fadeInUp');
            }
        });
    }, observerOptions);
    
    // Observe all cards and sections
    document.querySelectorAll('.card, .feature-card, .dashboard-card').forEach(el => {
        observer.observe(el);
    });
}

// ===== Notifications System =====
function setupNotifications() {
    // Create notification container
    const notificationContainer = document.createElement('div');
    notificationContainer.id = 'notification-container';
    notificationContainer.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        z-index: 9999;
        max-width: 400px;
    `;
    document.body.appendChild(notificationContainer);
}

function showNotification(message, type = 'info', duration = 5000) {
    const container = document.getElementById('notification-container');
    const notification = document.createElement('div');
    
    const typeClasses = {
        'success': 'alert-success',
        'error': 'alert-danger',
        'warning': 'alert-warning',
        'info': 'alert-info'
    };
    
    notification.className = `alert ${typeClasses[type]} alert-dismissible fade show`;
    notification.style.cssText = `
        margin-bottom: 10px;
        animation: slideInRight 0.3s ease-out;
    `;
    
    notification.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    container.appendChild(notification);
    
    // Auto remove after duration
    setTimeout(() => {
        if (notification.parentNode) {
            notification.remove();
        }
    }, duration);
}

// ===== Form Validation =====
function setupFormValidation() {
    const forms = document.querySelectorAll('form');
    
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            if (!validateForm(this)) {
                e.preventDefault();
                showNotification('Please fill in all required fields correctly', 'warning');
            }
        });
        
        // Real-time validation
        const inputs = form.querySelectorAll('input, select, textarea');
        inputs.forEach(input => {
            input.addEventListener('blur', () => validateField(input));
            input.addEventListener('input', () => clearFieldError(input));
        });
    });
}

function validateForm(form) {
    let isValid = true;
    const requiredFields = form.querySelectorAll('[required]');
    
    requiredFields.forEach(field => {
        if (!validateField(field)) {
            isValid = false;
        }
    });
    
    return isValid;
}

function validateField(field) {
    const value = field.value.trim();
    const type = field.type;
    let isValid = true;
    let message = '';
    
    // Required field validation
    if (field.hasAttribute('required') && !value) {
        isValid = false;
        message = 'This field is required';
    }
    
    // Email validation
    if (type === 'email' && value && !isValidEmail(value)) {
        isValid = false;
        message = 'Please enter a valid email address';
    }
    
    // Phone validation
    if (type === 'tel' && value && !isValidPhone(value)) {
        isValid = false;
        message = 'Please enter a valid phone number';
    }
    
    // Password validation
    if (type === 'password' && value && value.length < 6) {
        isValid = false;
        message = 'Password must be at least 6 characters';
    }
    
    if (!isValid) {
        showFieldError(field, message);
    } else {
        clearFieldError(field);
    }
    
    return isValid;
}

function showFieldError(field, message) {
    clearFieldError(field);
    
    field.classList.add('is-invalid');
    
    const errorDiv = document.createElement('div');
    errorDiv.className = 'invalid-feedback';
    errorDiv.textContent = message;
    
    field.parentNode.appendChild(errorDiv);
}

function clearFieldError(field) {
    field.classList.remove('is-invalid');
    const errorDiv = field.parentNode.querySelector('.invalid-feedback');
    if (errorDiv) {
        errorDiv.remove();
    }
}

// ===== Table Interactions =====
function setupTableInteractions() {
    const tables = document.querySelectorAll('.table');
    
    tables.forEach(table => {
        // Add hover effects
        const rows = table.querySelectorAll('tbody tr');
        rows.forEach(row => {
            row.addEventListener('mouseenter', function() {
                this.style.transform = 'scale(1.01)';
                this.style.boxShadow = '0 4px 8px rgba(0,0,0,0.1)';
            });
            
            row.addEventListener('mouseleave', function() {
                this.style.transform = 'scale(1)';
                this.style.boxShadow = 'none';
            });
        });
        
        // Add sorting functionality
        const headers = table.querySelectorAll('th[data-sort]');
        headers.forEach(header => {
            header.style.cursor = 'pointer';
            header.addEventListener('click', () => sortTable(table, header));
        });
    });
}

function sortTable(table, header) {
    const tbody = table.querySelector('tbody');
    const rows = Array.from(tbody.querySelectorAll('tr'));
    const column = header.dataset.sort;
    const isAscending = header.classList.contains('sort-asc');
    
    // Clear all sort classes
    table.querySelectorAll('th').forEach(th => {
        th.classList.remove('sort-asc', 'sort-desc');
    });
    
    // Add appropriate sort class
    header.classList.add(isAscending ? 'sort-desc' : 'sort-asc');
    
    // Sort rows
    rows.sort((a, b) => {
        const aValue = a.querySelector(`td:nth-child(${getColumnIndex(header)})`).textContent.trim();
        const bValue = b.querySelector(`td:nth-child(${getColumnIndex(header)})`).textContent.trim();
        
        if (isAscending) {
            return bValue.localeCompare(aValue);
        } else {
            return aValue.localeCompare(bValue);
        }
    });
    
    // Reorder rows in DOM
    rows.forEach(row => tbody.appendChild(row));
}

function getColumnIndex(header) {
    return Array.from(header.parentNode.children).indexOf(header) + 1;
}

// ===== Button Interactions =====
function handleButtonClicks(e) {
    const button = e.target.closest('button, .btn');
    if (!button) return;
    
    // Add loading state
    if (button.type === 'submit' || button.classList.contains('btn-primary')) {
        addLoadingState(button);
    }
    
    // Handle specific button types
    if (button.classList.contains('btn-delete')) {
        handleDeleteClick(button, e);
    }
    
    if (button.classList.contains('btn-edit')) {
        handleEditClick(button, e);
    }
}

function addLoadingState(button) {
    const originalText = button.textContent;
    button.disabled = true;
    button.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Loading...';
    
    // Remove loading state after 3 seconds (adjust as needed)
    setTimeout(() => {
        button.disabled = false;
        button.textContent = originalText;
    }, 3000);
}

function handleDeleteClick(button, e) {
    e.preventDefault();
    
    const itemName = button.dataset.itemName || 'item';
    
    if (confirm(`Are you sure you want to delete this ${itemName}?`)) {
        // Add loading state
        addLoadingState(button);
        
        // Simulate deletion (replace with actual API call)
        setTimeout(() => {
            showNotification(`${itemName} deleted successfully`, 'success');
            button.closest('tr')?.remove();
        }, 1000);
    }
}

function handleEditClick(button, e) {
    e.preventDefault();
    
    const itemId = button.dataset.itemId;
    if (itemId) {
        // Redirect to edit page or open modal
        window.location.href = button.href;
    }
}

// ===== Responsive Features =====
function setupResponsiveFeatures() {
    // Mobile menu toggle
    const navbarToggler = document.querySelector('.navbar-toggler');
    const navbarCollapse = document.querySelector('.navbar-collapse');
    
    if (navbarToggler && navbarCollapse) {
        navbarToggler.addEventListener('click', () => {
            navbarCollapse.classList.toggle('show');
        });
    }
    
    // Responsive table
    const tables = document.querySelectorAll('.table-responsive');
    tables.forEach(table => {
        if (window.innerWidth < 768) {
            table.classList.add('table-sm');
        }
    });
    
    // Window resize handler
    window.addEventListener('resize', debounce(() => {
        handleResponsiveChanges();
    }, 250));
}

function handleResponsiveChanges() {
    const width = window.innerWidth;
    
    // Adjust table size
    const tables = document.querySelectorAll('.table-responsive');
    tables.forEach(table => {
        if (width < 768) {
            table.classList.add('table-sm');
        } else {
            table.classList.remove('table-sm');
        }
    });
    
    // Adjust card layout
    const cards = document.querySelectorAll('.card');
    cards.forEach(card => {
        if (width < 576) {
            card.classList.add('card-sm');
        } else {
            card.classList.remove('card-sm');
        }
    });
}

// ===== Utility Functions =====
function isValidEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

function isValidPhone(phone) {
    const phoneRegex = /^[\+]?[1-9][\d]{0,15}$/;
    return phoneRegex.test(phone.replace(/\s/g, ''));
}

function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}


// ===== Tooltips =====
function initializeTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

// ===== Modals =====
function initializeModals() {
    const modals = document.querySelectorAll('.modal');
    modals.forEach(modal => {
        modal.addEventListener('shown.bs.modal', function() {
            const firstInput = this.querySelector('input, select, textarea');
            if (firstInput) {
                firstInput.focus();
            }
        });
    });
}

// ===== Smooth Scrolling =====
function setupSmoothScrolling() {
    const links = document.querySelectorAll('a[href^="#"]');
    links.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
}

// ===== Charts =====
function initializeCharts() {
    // Initialize any charts if Chart.js is loaded
    if (typeof Chart !== 'undefined') {
        const chartElements = document.querySelectorAll('[data-chart]');
        chartElements.forEach(element => {
            const chartType = element.dataset.chart;
            const chartData = JSON.parse(element.dataset.chartData || '{}');
            
            new Chart(element, {
                type: chartType,
                data: chartData,
                options: {
                    responsive: true,
                    maintainAspectRatio: false
                }
            });
        });
    }
}


// ===== Keyboard Shortcuts =====
function handleKeyboardShortcuts(e) {
    // Ctrl/Cmd + K for search
    if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
        e.preventDefault();
        const searchInput = document.querySelector('input[type="search"]');
        if (searchInput) {
            searchInput.focus();
        }
    }
    
    // Escape to close modals
    if (e.key === 'Escape') {
        const openModal = document.querySelector('.modal.show');
        if (openModal) {
            const modal = bootstrap.Modal.getInstance(openModal);
            if (modal) {
                modal.hide();
            }
        }
    }
}

// ===== Form Submission Handler =====
function handleFormSubmission(e) {
    const form = e.target;
    
    // Add loading state to submit button
    const submitButton = form.querySelector('button[type="submit"]');
    if (submitButton) {
        addLoadingState(submitButton);
    }
    
    // Show success message after form submission
    setTimeout(() => {
        showNotification('Form submitted successfully', 'success');
    }, 1000);
}

// ===== Export Functions for Global Use =====
window.eHospitality = {
    showNotification,
    validateForm,
    addLoadingState,
};

// ===== CSS Animations =====
const style = document.createElement('style');
style.textContent = `
    @keyframes slideInRight {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    .navbar-scrolled {
        transition: all 0.3s ease;
    }
    
    .table th[data-sort] {
        position: relative;
    }
    
    .table th[data-sort]:after {
        content: '↕';
        position: absolute;
        right: 8px;
        opacity: 0.5;
    }
    
    .table th.sort-asc:after {
        content: '↑';
        opacity: 1;
    }
    
    .table th.sort-desc:after {
        content: '↓';
        opacity: 1;
    }
    
    .card-sm {
        padding: 1rem;
    }
    
    .dark-theme {
        --gray-100: #1a1a1a;
        --gray-200: #2d2d2d;
        --gray-300: #404040;
        --gray-400: #525252;
        --gray-500: #737373;
        --gray-600: #a3a3a3;
        --gray-700: #d4d4d4;
        --gray-800: #e5e5e5;
        --gray-900: #f5f5f5;
    }
`;
document.head.appendChild(style);

console.log('🏥 eHospitality JavaScript loaded successfully');
