/**
 * GASH BANK - JavaScript Functionality
 * Bank Management System
 */

document.addEventListener('DOMContentLoaded', function() {
    // Initialize all components
    initAlerts();
    initTooltips();
    initConfirmations();
    initAutoRefresh();
    initFormValidations();
});

/**
 * Auto-dismiss alerts after 5 seconds
 */
function initAlerts() {
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            const closeBtn = alert.querySelector('.btn-close');
            if (closeBtn) {
                closeBtn.click();
            }
        }, 5000);
    });
}

/**
 * Initialize Bootstrap tooltips
 */
function initTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

/**
 * Initialize confirmation dialogs for dangerous actions
 */
function initConfirmations() {
    const confirmButtons = document.querySelectorAll('[data-confirm]');
    confirmButtons.forEach(function(button) {
        button.addEventListener('click', function(e) {
            const message = this.getAttribute('data-confirm') || 'Êtes-vous sûr de vouloir effectuer cette action ?';
            if (!confirm(message)) {
                e.preventDefault();
                return false;
            }
        });
    });
}

/**
 * Auto-refresh page every 30 seconds for dashboards
 */
function initAutoRefresh() {
    const refreshElement = document.getElementById('auto-refresh');
    if (refreshElement) {
        setInterval(function() {
            const url = window.location.href;
            fetch(url, {
                headers: {
                    'X-Requested-With': 'XMLHttpRequest'
                }
            })
            .then(response => response.text())
            .then(html => {
                const parser = new DOMParser();
                const doc = parser.parseFromString(html, 'text/html');
                const content = doc.querySelector('.content-wrapper');
                const currentContent = document.querySelector('.content-wrapper');
                if (content && currentContent) {
                    currentContent.innerHTML = content.innerHTML;
                }
            })
            .catch(error => console.log('Refresh failed:', error));
        }, 30000);
    }
}

/**
 * Initialize form validations
 */
function initFormValidations() {
    const forms = document.querySelectorAll('form.needs-validation');
    forms.forEach(function(form) {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        }, false);
    });
}

/**
 * Format currency value
 */
function formatCurrency(amount, currency = '€') {
    return new Intl.NumberFormat('fr-FR', {
        style: 'currency',
        currency: 'EUR'
    }).format(amount);
}

/**
 * Format date value
 */
function formatDate(dateString) {
    const options = { 
        year: 'numeric', 
        month: '2-digit', 
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
    };
    return new Date(dateString).toLocaleDateString('fr-FR', options);
}

/**
 * Show loading state on button
 */
function setButtonLoading(button, loadingText = 'Chargement...') {
    const originalText = button.innerHTML;
    button.setAttribute('data-original-text', originalText);
    button.innerHTML = `<span class="spinner-border spinner-border-sm me-2"></span>${loadingText}`;
    button.disabled = true;
}

/**
 * Reset button loading state
 */
function resetButtonLoading(button) {
    const originalText = button.getAttribute('data-original-text');
    if (originalText) {
        button.innerHTML = originalText;
        button.disabled = false;
        button.removeAttribute('data-original-text');
    }
}

/**
 * Show toast notification
 */
function showToast(type, message) {
    const toastContainer = document.querySelector('.toast-container') || createToastContainer();
    const toastId = 'toast-' + Date.now();
    
    const toastHTML = `
        <div id="${toastId}" class="toast align-items-center text-white bg-${type} border-0" role="alert">
            <div class="d-flex">
                <div class="toast-body">
                    ${message}
                </div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>
        </div>
    `;
    
    toastContainer.insertAdjacentHTML('beforeend', toastHTML);
    const toastElement = document.getElementById(toastId);
    const toast = new bootstrap.Toast(toastElement, {
        autohide: true,
        delay: 5000
    });
    toast.show();
    
    toastElement.addEventListener('hidden.bs.toast', function() {
        this.remove();
    });
}

/**
 * Create toast container if it doesn't exist
 */
function createToastContainer() {
    const container = document.createElement('div');
    container.className = 'toast-container position-fixed top-0 end-0 p-3';
    document.body.appendChild(container);
    return container;
}

/**
 * Copy text to clipboard
 */
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(function() {
        showToast('success', 'Copié dans le presse-papiers !');
    }).catch(function(err) {
        showToast('danger', 'Erreur lors de la copie');
        console.error('Copy failed:', err);
    });
}

/**
 * Search/filter table rows
 */
function filterTable(tableId, searchText, columnIndices = [0, 1, 2]) {
    const table = document.getElementById(tableId);
    if (!table) return;
    
    const rows = table.querySelectorAll('tbody tr');
    searchText = searchText.toLowerCase();
    
    rows.forEach(function(row) {
        let match = false;
        columnIndices.forEach(function(index) {
            const cell = row.cells[index];
            if (cell && cell.textContent.toLowerCase().includes(searchText)) {
                match = true;
            }
        });
        row.style.display = match ? '' : 'none';
    });
}

/**
 * Sort table by column
 */
function sortTable(tableId, columnIndex) {
    const table = document.getElementById(tableId);
    if (!table) return;
    
    const tbody = table.querySelector('tbody');
    const rows = Array.from(tbody.querySelectorAll('tr'));
    
    rows.sort(function(rowA, rowB) {
        const cellA = rowA.cells[columnIndex];
        const cellB = rowB.cells[columnIndex];
        const valueA = cellA ? cellA.textContent.trim() : '';
        const valueB = cellB ? cellB.textContent.trim() : '';
        
        // Try numeric comparison
        const numA = parseFloat(valueA.replace(/[^\d.-]/g, ''));
        const numB = parseFloat(valueB.replace(/[^\d.-]/g, ''));
        
        if (!isNaN(numA) && !isNaN(numB)) {
            return numA - numB;
        }
        
        return valueA.localeCompare(valueB);
    });
    
    rows.forEach(function(row) {
        tbody.appendChild(row);
    });
}

/**
 * Export table to CSV
 */
function exportTableToCSV(tableId, filename) {
    const table = document.getElementById(tableId);
    if (!table) return;
    
    let csv = [];
    const rows = table.querySelectorAll('tr');
    
    rows.forEach(function(row) {
        const cols = row.querySelectorAll('td, th');
        const rowData = [];
        cols.forEach(function(col) {
            let data = col.textContent.trim();
            data = data.replace(/"/g, '""');
            rowData.push(`"${data}"`);
        });
        csv.push(rowData.join(','));
    });
    
    const csvFile = new Blob([csv.join('\n')], {type: 'text/csv'});
    const downloadLink = document.createElement('a');
    downloadLink.download = filename || 'export.csv';
    downloadLink.href = window.URL.createObjectURL(csvFile);
    downloadLink.style.display = 'none';
    document.body.appendChild(downloadLink);
    downloadLink.click();
    document.body.removeChild(downloadLink);
}

/**
 * Handle AJAX form submission
 */
function submitFormAsync(formId, successCallback, errorCallback) {
    const form = document.getElementById(formId);
    if (!form) return;
    
    const formData = new FormData(form);
    const submitButton = form.querySelector('[type="submit"]');
    
    if (submitButton) {
        setButtonLoading(submitButton);
    }
    
    fetch(form.action, {
        method: 'POST',
        body: formData,
        headers: {
            'X-Requested-With': 'XMLHttpRequest'
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showToast('success', data.message || 'Opération réussie !');
            if (successCallback) successCallback(data);
        } else {
            showToast('danger', data.message || 'Une erreur est survenue.');
            if (errorCallback) errorCallback(data);
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showToast('danger', 'Une erreur est survenue. Veuillez réessayer.');
        if (errorCallback) errorCallback(error);
    })
    .finally(() => {
        if (submitButton) {
            resetButtonLoading(submitButton);
        }
    });
}

/**
 * Load more content (infinite scroll or load more button)
 */
function loadMore(url, containerId, callback) {
    const container = document.getElementById(containerId);
    if (!container) return;
    
    const loadingIndicator = container.querySelector('.loading-indicator');
    if (loadingIndicator) {
        loadingIndicator.style.display = 'block';
    }
    
    fetch(url, {
        headers: {
            'X-Requested-With': 'XMLHttpRequest'
        }
    })
    .then(response => response.text())
    .then(html => {
        const parser = new DOMParser();
        const doc = parser.parseFromString(html, 'text/html');
        const newContent = doc.querySelector('.more-content');
        
        if (newContent) {
            container.insertAdjacentHTML('beforeend', newContent.innerHTML);
            if (callback) callback(doc);
        }
        
        // Hide load more button if no more content
        const loadMoreBtn = document.querySelector('.load-more-btn');
        if (loadMoreBtn && doc.querySelector('.has-more') === null) {
            loadMoreBtn.style.display = 'none';
        }
    })
    .catch(error => {
        console.error('Load more failed:', error);
        showToast('danger', 'Erreur lors du chargement.');
    })
    .finally(() => {
        if (loadingIndicator) {
            loadingIndicator.style.display = 'none';
        }
    });
}

/**
 * Delete item with confirmation
 */
function deleteItem(url, successMessage, redirectUrl) {
    if (!confirm('Êtes-vous sûr de vouloir supprimer cet élément ? Cette action est irréversible.')) {
        return;
    }
    
    fetch(url, {
        method: 'POST',
        headers: {
            'X-Requested-With': 'XMLHttpRequest',
            'X-CSRFToken': getCookie('csrftoken')
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showToast('success', successMessage || 'Élément supprimé avec succès.');
            if (redirectUrl) {
                setTimeout(function() {
                    window.location.href = redirectUrl;
                }, 1000);
            } else {
                // Remove row from table
                const row = document.querySelector(`[data-id="${data.id}"]`);
                if (row) {
                    row.remove();
                }
            }
        } else {
            showToast('danger', data.message || 'Erreur lors de la suppression.');
        }
    })
    .catch(error => {
        console.error('Delete failed:', error);
        showToast('danger', 'Erreur lors de la suppression.');
    });
}

/**
 * Get cookie by name
 */
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

/**
 * Initialize DataTable (if available)
 */
function initDataTable(tableId, options = {}) {
    if (typeof $.fn.DataTable !== 'undefined') {
        const defaultOptions = {
            language: {
                url: '//cdn.datatables.net/plug-ins/1.13.6/i18n/fr-FR.json'
            },
            pageLength: 10,
            lengthMenu: [[10, 25, 50, -1], [10, 25, 50, 'Tous']],
            responsive: true
        };
        const mergedOptions = Object.assign({}, defaultOptions, options);
        $(`#${tableId}`).DataTable(mergedOptions);
    }
}

/**
 * Print specific element
 */
function printElement(elementId) {
    const element = document.getElementById(elementId);
    if (!element) return;
    
    const printWindow = window.open('', '_blank');
    printWindow.document.write(`
        <!DOCTYPE html>
        <html>
        <head>
            <title>Impression - GASH BANK</title>
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
            <style>
                body { padding: 20px; }
                @media print {
                    .no-print { display: none !important; }
                }
            </style>
        </head>
        <body>
            ${element.innerHTML}
        </body>
        </html>
    `);
    printWindow.document.close();
    printWindow.focus();
    setTimeout(function() {
        printWindow.print();
        printWindow.close();
    }, 250);
}

/**
 * Format account number with spaces
 */
function formatAccountNumber(accountNumber) {
    if (!accountNumber) return '';
    return accountNumber.replace(/(.{4})/g, '$1 ').trim();
}

/**
 * Validate amount input (positive number with 2 decimal places)
 */
function validateAmount(input) {
    input.addEventListener('input', function() {
        let value = this.value.replace(/[^0-9.]/g, '');
        const parts = value.split('.');
        if (parts.length > 2) {
            value = parts[0] + '.' + parts.slice(1).join('');
        }
        if (parts[1] && parts[1].length > 2) {
            value = parts[0] + '.' + parts[1].slice(0, 2);
        }
        this.value = value;
    });
}

// Export functions to global scope
window.GashBank = {
    formatCurrency,
    formatDate,
    showToast,
    copyToClipboard,
    filterTable,
    sortTable,
    exportTableToCSV,
    submitFormAsync,
    deleteItem,
    setButtonLoading,
    resetButtonLoading,
    printElement,
    formatAccountNumber,
    validateAmount
};

