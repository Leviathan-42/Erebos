// Erebos Dashboard JavaScript

// Statistics
let stats = {
    total: 0,
    successful: 0,
    failed: 0
};

// Request History
let history = [];

// Store current proxy URL for opening in new tab
let currentProxyUrl = null;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    initializeEventListeners();
    updateStats();
    loadHistory();
});

function initializeEventListeners() {
    const proxyBtn = document.getElementById('proxy-btn');
    const clearBtn = document.getElementById('clear-btn');
    const copyBtn = document.getElementById('copy-btn');
    const openTabBtn = document.getElementById('open-tab-btn');
    const targetUrl = document.getElementById('target-url');

    proxyBtn.addEventListener('click', handleProxyRequest);
    clearBtn.addEventListener('click', clearForm);
    copyBtn.addEventListener('click', copyResponse);
    openTabBtn.addEventListener('click', openInNewTab);
    
    targetUrl.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            handleProxyRequest();
        }
    });
}

async function handleProxyRequest() {
    const targetUrl = document.getElementById('target-url').value.trim();
    const responseBody = document.getElementById('response-body');
    const responseStatus = document.querySelector('.status-value');
    const proxyBtn = document.getElementById('proxy-btn');
    
    if (!targetUrl) {
        showError('Please enter a target URL');
        return;
    }

    // Validate URL
    try {
        new URL(targetUrl);
    } catch (e) {
        showError('Invalid URL format. Please use http:// or https://');
        return;
    }

    // Update UI
    proxyBtn.disabled = true;
    proxyBtn.innerHTML = '<span>Processing...</span>';
    responseBody.textContent = 'Sending request through shadows...';
    responseStatus.textContent = 'Processing';
    responseStatus.style.color = '#2e003e';

    try {
        const proxyUrl = `http://localhost:8080/proxy?url=${encodeURIComponent(targetUrl)}`;
        currentProxyUrl = proxyUrl; // Store for opening in new tab
        const startTime = Date.now();
        
        const response = await fetch(proxyUrl, {
            method: 'GET',
            headers: {
                'X-Proxy-Request': 'Erebos'
            }
        });

        const endTime = Date.now();
        const duration = endTime - startTime;

        const responseText = await response.text();
        const contentType = response.headers.get('content-type') || '';
        
        // Update response display
        responseBody.textContent = responseText.length > 10000 
            ? responseText.substring(0, 10000) + '\n\n... (truncated, response too long)'
            : responseText;

        // Update status
        const statusCode = response.status;
        responseStatus.textContent = `${statusCode} ${response.statusText}`;
        responseStatus.style.color = statusCode >= 200 && statusCode < 300 ? '#2e003e' : '#ff4444';

        // Show "Open in New Tab" button for successful HTML responses
        const openTabBtn = document.getElementById('open-tab-btn');
        if (statusCode >= 200 && statusCode < 300 && contentType.includes('text/html')) {
            openTabBtn.style.display = 'inline-flex';
        } else if (statusCode >= 200 && statusCode < 300) {
            // Show button for any successful response (user can try to view it)
            openTabBtn.style.display = 'inline-flex';
        } else {
            openTabBtn.style.display = 'none';
        }

        // Update statistics
        stats.total++;
        if (statusCode >= 200 && statusCode < 300) {
            stats.successful++;
        } else {
            stats.failed++;
        }
        updateStats();

        // Add to history
        addToHistory({
            url: targetUrl,
            status: statusCode,
            duration: duration,
            timestamp: new Date().toLocaleTimeString()
        });

    } catch (error) {
        let errorMessage = error.message;
        
        // Hide "Open in New Tab" button on error
        document.getElementById('open-tab-btn').style.display = 'none';
        currentProxyUrl = null;
        
        // Provide more helpful error messages
        if (error.message.includes('Failed to fetch') || error.message.includes('NetworkError')) {
            errorMessage = 'Network Error: Cannot connect to proxy server. Make sure Erebos is running on localhost:8080';
        } else if (error.message.includes('CORS')) {
            errorMessage = 'CORS Error: Cross-origin request blocked. This should be fixed in the latest version.';
        }
        
        responseBody.textContent = `Error: ${errorMessage}\n\nTroubleshooting:\n1. Check that the proxy server is running (python erebos.py)\n2. Verify the server is on http://localhost:8080\n3. Check browser console for more details`;
        responseStatus.textContent = 'Error';
        responseStatus.style.color = '#ff4444';
        stats.total++;
        stats.failed++;
        updateStats();
        
        console.error('Proxy request error:', error);
    } finally {
        proxyBtn.disabled = false;
        proxyBtn.innerHTML = '<span>Forward Request</span><svg width="16" height="16" viewBox="0 0 16 16" fill="none"><path d="M8 1L15 8L8 15M15 8H1" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>';
    }
}

function clearForm() {
    document.getElementById('target-url').value = '';
    document.getElementById('response-body').textContent = 'Waiting for request...';
    document.querySelector('.status-value').textContent = 'Ready';
    document.querySelector('.status-value').style.color = '#2e003e';
    document.getElementById('open-tab-btn').style.display = 'none';
    currentProxyUrl = null;
}

function openInNewTab() {
    if (currentProxyUrl) {
        window.open(currentProxyUrl, '_blank');
    }
}

function copyResponse() {
    const responseBody = document.getElementById('response-body').textContent;
    navigator.clipboard.writeText(responseBody).then(() => {
        const copyBtn = document.getElementById('copy-btn');
        const originalText = copyBtn.textContent;
        copyBtn.textContent = 'Copied!';
        setTimeout(() => {
            copyBtn.textContent = originalText;
        }, 2000);
    });
}

function updateStats() {
    document.getElementById('total-requests').textContent = stats.total;
    document.getElementById('successful-requests').textContent = stats.successful;
    document.getElementById('failed-requests').textContent = stats.failed;
}

function addToHistory(item) {
    history.unshift(item);
    if (history.length > 20) {
        history.pop();
    }
    saveHistory();
    renderHistory();
}

function renderHistory() {
    const historyContainer = document.getElementById('request-history');
    
    if (history.length === 0) {
        historyContainer.innerHTML = '<div class="history-empty">No requests yet. Make your first proxy request above.</div>';
        return;
    }

    historyContainer.innerHTML = history.map((item, index) => `
        <div class="history-item" data-url="${escapeHtml(item.url)}" data-index="${index}">
            <div class="history-url">${escapeHtml(item.url)}</div>
            <div class="history-meta">
                <span class="history-status">${item.status}</span>
                <span>${item.duration}ms | ${item.timestamp}</span>
            </div>
        </div>
    `).join('');
    
    // Add event listeners to history items
    historyContainer.querySelectorAll('.history-item').forEach(item => {
        item.addEventListener('click', () => {
            const url = item.getAttribute('data-url');
            loadHistoryItem(url);
        });
    });
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function loadHistoryItem(url) {
    document.getElementById('target-url').value = url;
    // Scroll to top and trigger request
    window.scrollTo({ top: 0, behavior: 'smooth' });
    handleProxyRequest();
}

function loadHistory() {
    const saved = localStorage.getItem('erebos_history');
    if (saved) {
        try {
            history = JSON.parse(saved);
            renderHistory();
        } catch (e) {
            console.error('Error loading history:', e);
        }
    }
}

function saveHistory() {
    localStorage.setItem('erebos_history', JSON.stringify(history));
}

function showError(message) {
    const responseBody = document.getElementById('response-body');
    const responseStatus = document.querySelector('.status-value');
    responseBody.textContent = `Error: ${message}`;
    responseStatus.textContent = 'Error';
    responseStatus.style.color = '#ff4444';
}

