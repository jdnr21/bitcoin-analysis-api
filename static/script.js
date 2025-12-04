// API Base URL
const API_BASE = 'http://localhost:8000';

// DOM Elements
const transactionForm = document.getElementById('transactionForm');
const resultsContainer = document.getElementById('results');
const senderInput = document.getElementById('sender');
const receiverInput = document.getElementById('receiver');
const amountInput = document.getElementById('amount');

// Stats Elements
const totalAnalyzedEl = document.getElementById('totalAnalyzed');
const suspiciousCountEl = document.getElementById('suspiciousCount');
const normalCountEl = document.getElementById('normalCount');
const avgRiskEl = document.getElementById('avgRisk');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    loadStats();
    setInterval(loadStats, 5000); // Refresh stats every 5 seconds
});

// Form submission
transactionForm.addEventListener('submit', async (e) => {
    e.preventDefault();

    const transaction = {
        sender: senderInput.value,
        receiver: receiverInput.value,
        amount: parseFloat(amountInput.value)
    };

    await analyzeTransaction(transaction);
});

// Analyze single transaction
async function analyzeTransaction(transaction) {
    try {
        showLoading();

        const response = await fetch(`${API_BASE}/analyze`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(transaction)
        });

        if (!response.ok) {
            throw new Error('Analysis failed');
        }

        const result = await response.json();
        displayResult(result);
        loadStats();

    } catch (error) {
        console.error('Error:', error);
        alert('Failed to analyze transaction. Make sure the API server is running.');
    }
}

// Display analysis result
function displayResult(result) {
    // Remove empty state
    const emptyState = resultsContainer.querySelector('.empty-state');
    if (emptyState) {
        emptyState.remove();
    }

    // Create result element
    const resultEl = document.createElement('div');
    resultEl.className = 'result-item';

    const statusClass = result.is_suspicious ? 'status-suspicious' : 'status-normal';
    const statusText = result.is_suspicious ? '⚠️ SUSPICIOUS' : '✅ NORMAL';

    // Determine risk level
    let riskClass = 'risk-low';
    if (result.risk_score > 70) riskClass = 'risk-high';
    else if (result.risk_score > 40) riskClass = 'risk-medium';

    resultEl.innerHTML = `
        <div class="result-header">
            <span class="result-status ${statusClass}">${statusText}</span>
            <span style="color: var(--text-secondary); font-size: 0.85rem;">
                ${new Date(result.timestamp).toLocaleTimeString()}
            </span>
        </div>
        <div class="result-details">
            <p><strong>From:</strong> ${result.sender}</p>
            <p><strong>To:</strong> ${result.receiver}</p>
            <p><strong>Amount:</strong> ${result.amount} BTC</p>
            <p><strong>Action:</strong> ${result.action}</p>
            <p><strong>Confidence:</strong> ${(result.confidence * 100).toFixed(1)}%</p>
        </div>
        <div class="risk-score">
            <span style="font-size: 0.85rem; color: var(--text-secondary);">Risk Score:</span>
            <div class="risk-bar">
                <div class="risk-fill ${riskClass}" style="width: ${result.risk_score}%"></div>
            </div>
            <span style="font-size: 0.85rem; font-weight: 600;">${result.risk_score}</span>
        </div>
    `;

    // Add to top of results
    resultsContainer.insertBefore(resultEl, resultsContainer.firstChild);

    // Limit to 10 results
    while (resultsContainer.children.length > 10) {
        resultsContainer.removeChild(resultsContainer.lastChild);
    }
}

// Load statistics
async function loadStats() {
    try {
        const response = await fetch(`${API_BASE}/stats`);
        if (!response.ok) return;

        const stats = await response.json();

        // Update stats with animation
        animateValue(totalAnalyzedEl, stats.total_transactions);
        animateValue(suspiciousCountEl, stats.suspicious_count);
        animateValue(normalCountEl, stats.normal_count);
        animateValue(avgRiskEl, stats.avg_risk_score, true);

    } catch (error) {
        console.error('Failed to load stats:', error);
    }
}

// Animate number changes
function animateValue(element, newValue, isDecimal = false) {
    const currentValue = parseFloat(element.textContent) || 0;
    const difference = newValue - currentValue;
    const duration = 500;
    const steps = 20;
    const stepValue = difference / steps;
    const stepDuration = duration / steps;

    let currentStep = 0;

    const interval = setInterval(() => {
        currentStep++;
        const value = currentValue + (stepValue * currentStep);
        element.textContent = isDecimal ? value.toFixed(1) : Math.round(value);

        if (currentStep >= steps) {
            clearInterval(interval);
            element.textContent = isDecimal ? newValue.toFixed(1) : newValue;
        }
    }, stepDuration);
}

// Show loading state
function showLoading() {
    const emptyState = resultsContainer.querySelector('.empty-state');
    if (emptyState) {
        emptyState.innerHTML = '<div class="loading"></div><p style="margin-top: 1rem;">Analyzing transaction...</p>';
    }
}

// Generate random transaction
function generateRandomTransaction() {
    const randomWallet1 = Math.floor(Math.random() * 50);
    const randomWallet2 = Math.floor(Math.random() * 50);
    const randomAmount = (Math.random() * 5).toFixed(3);

    senderInput.value = `wallet_${randomWallet1}`;
    receiverInput.value = `wallet_${randomWallet2}`;
    amountInput.value = randomAmount;
}

// Analyze batch transactions
async function analyzeBatch() {
    const transactions = [];

    // Generate 10 random transactions
    for (let i = 0; i < 10; i++) {
        const randomWallet1 = Math.floor(Math.random() * 50);
        const randomWallet2 = Math.floor(Math.random() * 50);
        const randomAmount = parseFloat((Math.random() * 5).toFixed(3));

        transactions.push({
            sender: `wallet_${randomWallet1}`,
            receiver: `wallet_${randomWallet2}`,
            amount: randomAmount
        });
    }

    try {
        showLoading();

        const response = await fetch(`${API_BASE}/batch_analyze`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(transactions)
        });

        if (!response.ok) {
            throw new Error('Batch analysis failed');
        }

        const results = await response.json();

        // Display all results
        results.forEach(result => displayResult(result));
        loadStats();

    } catch (error) {
        console.error('Error:', error);
        alert('Failed to analyze batch. Make sure the API server is running.');
    }
}
