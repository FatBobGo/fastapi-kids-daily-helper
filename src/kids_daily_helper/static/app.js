// Kids Daily Helper - Frontend JavaScript

// API Base URL
const API_BASE = '/api';

// State
let activities = [];
let todayLogs = [];
let currentTab = 'weekly';
let charts = {
    weekly: null,
    monthly: null,
    activity: null
};

// Initialize app
document.addEventListener('DOMContentLoaded', async () => {
    await loadActivities();
    await loadTodayLogs();
    await loadStreak();
    await loadStatistics('weekly');
    setupEventListeners();
});

// Setup event listeners
function setupEventListeners() {
    // Tab switching
    document.querySelectorAll('.tab-button').forEach(button => {
        button.addEventListener('click', (e) => {
            switchTab(e.target.dataset.tab);
        });
    });
}

// Load activities from API
async function loadActivities() {
    try {
        const response = await fetch(`${API_BASE}/activities`);
        if (!response.ok) throw new Error('Failed to load activities');

        activities = await response.json();
        renderActivities();
    } catch (error) {
        console.error('Error loading activities:', error);
        showToast('Failed to load activities', 'error');
    }
}

// Load today's logs
async function loadTodayLogs() {
    try {
        const response = await fetch(`${API_BASE}/logs/today`);
        if (!response.ok) throw new Error('Failed to load logs');

        todayLogs = await response.json();
        updateActivityStates();
    } catch (error) {
        console.error('Error loading logs:', error);
    }
}

// Load streak
async function loadStreak() {
    try {
        const response = await fetch(`${API_BASE}/statistics/streak`);
        if (!response.ok) throw new Error('Failed to load streak');

        const data = await response.json();
        updateStreakDisplay(data.current_streak, data.message);
    } catch (error) {
        console.error('Error loading streak:', error);
    }
}

// Render activities grid
function renderActivities() {
    const grid = document.getElementById('activitiesGrid');
    grid.innerHTML = '';

    activities.forEach(activity => {
        const card = createActivityCard(activity);
        grid.appendChild(card);
    });
}

// Create activity card element
function createActivityCard(activity) {
    const card = document.createElement('div');
    card.className = 'activity-card';
    card.dataset.activityId = activity.id;

    const icon = document.createElement('span');
    icon.className = 'activity-icon';
    icon.textContent = activity.icon;

    const name = document.createElement('div');
    name.className = 'activity-name';
    name.textContent = activity.name;

    const description = document.createElement('div');
    description.className = 'activity-description';
    description.textContent = activity.description || '';

    card.appendChild(icon);
    card.appendChild(name);
    if (activity.description) {
        card.appendChild(description);
    }

    // Add click handler
    card.addEventListener('click', () => handleActivityClick(activity));

    return card;
}

// Update activity card states based on today's logs
function updateActivityStates() {
    const completedActivityIds = new Set(todayLogs.map(log => log.activity_id));

    document.querySelectorAll('.activity-card').forEach(card => {
        const activityId = parseInt(card.dataset.activityId);
        if (completedActivityIds.has(activityId)) {
            card.classList.add('completed');
        } else {
            card.classList.remove('completed');
        }
    });
}

// Handle activity card click
async function handleActivityClick(activity) {
    const card = document.querySelector(`[data-activity-id="${activity.id}"]`);

    // Check if already completed today
    const alreadyCompleted = todayLogs.some(log => log.activity_id === activity.id);

    if (alreadyCompleted) {
        showToast(`${activity.name} already completed today! 🎉`, 'info');
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/logs`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                activity_id: activity.id
            })
        });

        if (!response.ok) throw new Error('Failed to log activity');

        const log = await response.json();
        todayLogs.push(log);

        // Update UI
        card.classList.add('completed');
        showToast(`Great job! ${activity.name} completed! 🎉`);

        // Reload streak and statistics
        await loadStreak();
        await loadStatistics(currentTab);

    } catch (error) {
        console.error('Error logging activity:', error);
        showToast('Failed to log activity', 'error');
    }
}

// Update streak display
function updateStreakDisplay(streak, message) {
    document.getElementById('streakNumber').textContent = streak;
    document.getElementById('streakMessage').textContent = message;
}

// Switch tabs
async function switchTab(tab) {
    currentTab = tab;

    // Update tab buttons
    document.querySelectorAll('.tab-button').forEach(button => {
        if (button.dataset.tab === tab) {
            button.classList.add('active');
        } else {
            button.classList.remove('active');
        }
    });

    // Update tab panes
    document.querySelectorAll('.tab-pane').forEach(pane => {
        if (pane.id === `${tab}Tab`) {
            pane.classList.add('active');
        } else {
            pane.classList.remove('active');
        }
    });

    // Load statistics for the tab
    await loadStatistics(tab);
}

// Load statistics
async function loadStatistics(period) {
    try {
        const response = await fetch(`${API_BASE}/statistics/${period}`);
        if (!response.ok) throw new Error('Failed to load statistics');

        const data = await response.json();
        renderStatistics(period, data);
    } catch (error) {
        console.error('Error loading statistics:', error);
    }
}

// Render statistics charts
function renderStatistics(period, data) {
    // Render daily counts chart
    renderDailyChart(period, data);

    // Render activity breakdown chart
    renderActivityChart(data);
}

// Render daily counts chart
function renderDailyChart(period, data) {
    const canvasId = `${period}Chart`;
    const canvas = document.getElementById(canvasId);
    const ctx = canvas.getContext('2d');

    // Destroy existing chart
    if (charts[period]) {
        charts[period].destroy();
    }

    // Prepare data
    const dates = Object.keys(data.daily_counts).sort();
    const counts = dates.map(date => data.daily_counts[date]);

    // Format labels
    const labels = dates.map(date => {
        const d = new Date(date);
        return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
    });

    // Create chart
    charts[period] = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Activities Completed',
                data: counts,
                backgroundColor: createGradient(ctx, canvas),
                borderColor: '#6366f1',
                borderWidth: 2,
                borderRadius: 8,
                borderSkipped: false,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    backgroundColor: 'rgba(0, 0, 0, 0.8)',
                    padding: 12,
                    cornerRadius: 8,
                    titleFont: {
                        size: 14,
                        weight: 'bold'
                    },
                    bodyFont: {
                        size: 13
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        stepSize: 1,
                        font: {
                            size: 12
                        }
                    },
                    grid: {
                        color: 'rgba(0, 0, 0, 0.05)'
                    }
                },
                x: {
                    ticks: {
                        font: {
                            size: 11
                        },
                        maxRotation: 45,
                        minRotation: 45
                    },
                    grid: {
                        display: false
                    }
                }
            }
        }
    });
}

// Render activity breakdown chart
function renderActivityChart(data) {
    const canvas = document.getElementById('activityChart');
    const ctx = canvas.getContext('2d');

    // Destroy existing chart
    if (charts.activity) {
        charts.activity.destroy();
    }

    // Prepare data
    const activityNames = Object.keys(data.activity_counts);
    const activityCounts = Object.values(data.activity_counts);

    if (activityNames.length === 0) {
        // No data to display
        ctx.font = '16px Inter';
        ctx.fillStyle = '#6b7280';
        ctx.textAlign = 'center';
        ctx.fillText('No activities completed yet', canvas.width / 2, canvas.height / 2);
        return;
    }

    // Create chart
    charts.activity = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: activityNames,
            datasets: [{
                data: activityCounts,
                backgroundColor: [
                    '#6366f1',
                    '#ec4899',
                    '#10b981',
                    '#f59e0b',
                    '#8b5cf6',
                    '#14b8a6',
                    '#f97316',
                    '#06b6d4'
                ],
                borderWidth: 3,
                borderColor: '#ffffff'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                datalabels: {
                    color: '#ffffff',
                    font: {
                        size: 16,
                        weight: 'bold'
                    },
                    formatter: function (value, context) {
                        const total = context.dataset.data.reduce((a, b) => a + b, 0);
                        const percentage = ((value / total) * 100).toFixed(1);
                        return `${percentage}%`;
                    },
                    textAlign: 'center',
                    anchor: 'center',
                    align: 'center',
                    offset: 0,
                    // Only show label if percentage is significant enough
                    display: function (context) {
                        const total = context.dataset.data.reduce((a, b) => a + b, 0);
                        const percentage = (context.dataset.data[context.dataIndex] / total) * 100;
                        return percentage > 8; // Only show if > 8%
                    }
                },
                legend: {
                    position: 'bottom',
                    labels: {
                        padding: 15,
                        font: {
                            size: 13,
                            weight: '500'
                        },
                        usePointStyle: true,
                        pointStyle: 'circle',
                        generateLabels: function (chart) {
                            const data = chart.data;
                            const total = data.datasets[0].data.reduce((a, b) => a + b, 0);

                            return data.labels.map((label, i) => {
                                const value = data.datasets[0].data[i];
                                const percentage = ((value / total) * 100).toFixed(1);

                                return {
                                    text: `${label}: ${value} (${percentage}%)`,
                                    fillStyle: data.datasets[0].backgroundColor[i],
                                    hidden: false,
                                    index: i
                                };
                            });
                        }
                    }
                },
                tooltip: {
                    backgroundColor: 'rgba(0, 0, 0, 0.8)',
                    padding: 12,
                    cornerRadius: 8,
                    titleFont: {
                        size: 14,
                        weight: 'bold'
                    },
                    bodyFont: {
                        size: 13
                    },
                    callbacks: {
                        label: function (context) {
                            const label = context.label || '';
                            const value = context.parsed || 0;
                            const total = context.dataset.data.reduce((a, b) => a + b, 0);
                            const percentage = ((value / total) * 100).toFixed(1);
                            return `${label}: ${value} (${percentage}%)`;
                        }
                    }
                }
            }
        },
        plugins: [ChartDataLabels]
    });
}

// Create gradient for bar chart
function createGradient(ctx, canvas) {
    const gradient = ctx.createLinearGradient(0, 0, 0, canvas.height);
    gradient.addColorStop(0, 'rgba(99, 102, 241, 0.8)');
    gradient.addColorStop(1, 'rgba(236, 72, 153, 0.8)');
    return gradient;
}

// Show toast notification
function showToast(message, type = 'success') {
    const toast = document.getElementById('toast');
    const toastMessage = document.getElementById('toastMessage');

    toastMessage.textContent = message;
    toast.classList.add('show');

    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}
