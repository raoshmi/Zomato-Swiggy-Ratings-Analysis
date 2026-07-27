document.addEventListener('DOMContentLoaded', () => {
    initRatingDistChart();
    initSegmentedDriversChart();
    initOLSWaterfallChart();
    initROISlider();
    initTableSearch();
});

// Chart 1: Rating Distribution Chart
function initRatingDistChart() {
    const ctx = document.getElementById('ratingDistChart').getContext('2d');
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['1.5-2.0', '2.1-2.5', '2.6-3.0', '3.1-3.5', '3.6-4.0', '4.1-4.5', '4.6-5.0'],
            datasets: [{
                label: 'Restaurant Count',
                data: [120, 380, 1140, 2950, 3110, 1180, 157],
                backgroundColor: '#E23744',
                borderRadius: 6
            }]
        },
        options: {
            responsive: true,
            plugins: { legend: { display: false } },
            scales: {
                x: { grid: { display: false }, ticks: { color: '#9DA4B4' } },
                y: { grid: { color: '#282C36' }, ticks: { color: '#9DA4B4' } }
            }
        }
    });
}

// Chart 2: Segmented Drivers (Budget vs Premium)
function initSegmentedDriversChart() {
    const ctx = document.getElementById('segmentedDriversChart').getContext('2d');
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Delivery Speed', 'Votes / Reviews', 'Online Order Option', 'Table Reservation', 'Cuisine Variety'],
            datasets: [
                {
                    label: 'Budget Tier (<= ₹400)',
                    data: [42.1, 28.4, 18.5, 2.1, 8.9],
                    backgroundColor: '#00C853'
                },
                {
                    label: 'Premium Tier (> ₹600)',
                    data: [12.4, 31.2, 8.5, 38.5, 9.4],
                    backgroundColor: '#FFB800'
                }
            ]
        },
        options: {
            responsive: true,
            plugins: { legend: { labels: { color: '#FFFFFF' } } },
            scales: {
                x: { grid: { display: false }, ticks: { color: '#9DA4B4' } },
                y: { grid: { color: '#282C36' }, ticks: { color: '#9DA4B4' } }
            }
        }
    });
}

// Chart 3: Standardized OLS Rating Driver Waterfall
function initOLSWaterfallChart() {
    const ctx = document.getElementById('olsWaterfallChart').getContext('2d');
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: [
                'Review Volume (Votes)',
                'Online Order Enablement',
                'Table Reservation',
                'Cuisine Specialization',
                'Unmatched Price Inflation'
            ],
            datasets: [{
                label: 'Standardized Rating Impact Coefficient',
                data: [0.221, 0.142, 0.118, 0.065, -0.085],
                backgroundColor: ['#00C853', '#00C853', '#00C853', '#00C853', '#E23744'],
                borderRadius: 6
            }]
        },
        options: {
            responsive: true,
            indexAxis: 'y',
            plugins: { legend: { display: false } },
            scales: {
                x: { grid: { color: '#282C36' }, ticks: { color: '#9DA4B4' } },
                y: { grid: { display: false }, ticks: { color: '#FFFFFF' } }
            }
        }
    });
}

// Table Search Filtering
function initTableSearch() {
    const input = document.getElementById('tableSearchInput');
    const table = document.getElementById('scorecardTable');
    if (!input || !table) return;

    input.addEventListener('keyup', () => {
        const filter = input.value.toLowerCase();
        const rows = table.getElementsByTagName('tr');

        for (let i = 1; i < rows.length; i++) {
            const rowText = rows[i].textContent.toLowerCase();
            if (rowText.includes(filter)) {
                rows[i].style.display = '';
            } else {
                rows[i].style.display = 'none';
            }
        }
    });
}

// Interactive ROI & Subsidy Slider
function initROISlider() {
    const slider = document.getElementById('budgetSlider');
    const budgetVal = document.getElementById('budgetValue');
    const outletsVal = document.getElementById('outletsVal');
    const ratingLiftVal = document.getElementById('ratingLiftVal');
    const govBoostVal = document.getElementById('govBoostVal');
    const revenueGainVal = document.getElementById('revenueGainVal');

    if (!slider) return;

    slider.addEventListener('input', (e) => {
        const val = parseFloat(e.target.value);
        budgetVal.textContent = `$${val.toFixed(1)}M`;
        
        const outlets = Math.round((val * 1000000) / 1400);
        const ratingLift = Math.min(0.35, 0.12 + (val * 0.03));
        const govBoost = Math.min(40.0, 8.5 + (val * 2.6));
        const revenue = val * 1.52;
        
        outletsVal.textContent = outlets.toLocaleString();
        ratingLiftVal.textContent = `+${ratingLift.toFixed(2)} pts`;
        govBoostVal.textContent = `+${govBoost.toFixed(1)}%`;
        revenueGainVal.textContent = `$${revenue.toFixed(2)}M`;
    });
}
