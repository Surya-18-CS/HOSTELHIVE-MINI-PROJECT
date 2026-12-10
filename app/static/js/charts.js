/**
 * HOSTELHIVE CHART.JS DATA DASHBOARDS
 */

document.addEventListener('DOMContentLoaded', function () {
    const complaintStatusCtx = document.getElementById('complaintStatusChart');
    const occupancyCtx = document.getElementById('hostelOccupancyChart');
    const priorityCtx = document.getElementById('priorityDistributionChart');
    const messRatingCtx = document.getElementById('messRatingChart');

    if (!complaintStatusCtx && !occupancyCtx && !priorityCtx && !messRatingCtx) return;

    function getThemePalette() {
        const isDark = (document.documentElement.getAttribute('data-bs-theme') || 'dark') === 'dark';
        return {
            text: isDark ? '#F5F3EF' : '#334155',
            muted: isDark ? '#D8D6D0' : '#64748B',
            grid: isDark ? 'rgba(245, 243, 239, 0.12)' : 'rgba(15, 23, 42, 0.08)'
        };
    }

    const charts = [];

    function applyChartTheme(chart) {
        const pal = getThemePalette();
        if (chart.options.plugins && chart.options.plugins.legend && chart.options.plugins.legend.labels) {
            chart.options.plugins.legend.labels.color = pal.text;
        }
        if (chart.options.scales) {
            Object.values(chart.options.scales).forEach(scale => {
                if (scale.ticks) scale.ticks.color = pal.muted;
                if (scale.grid) scale.grid.color = pal.grid;
            });
        }
        chart.update('none');
    }

    const observer = new MutationObserver(function () {
        charts.forEach(applyChartTheme);
    });
    observer.observe(document.documentElement, { attributes: true, attributeFilter: ['data-bs-theme'] });

    fetch('/reports/api/metrics')
        .then(res => res.json())
        .then(data => {
            const pal = getThemePalette();

            // 1. Complaint Category Bar Chart
            if (complaintStatusCtx && data.categories) {
                charts.push(new Chart(complaintStatusCtx, {
                    type: 'bar',
                    data: {
                        labels: data.categories.labels,
                        datasets: [{
                            label: 'Reported Incidents',
                            data: data.categories.data,
                            backgroundColor: '#3B82F6',
                            borderRadius: 6
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: { legend: { display: false, labels: { color: pal.text } } },
                        scales: {
                            x: { ticks: { color: pal.muted }, grid: { color: pal.grid } },
                            y: { beginAtZero: true, ticks: { precision: 0, color: pal.muted }, grid: { color: pal.grid } }
                        }
                    }
                }));
            }

            // 2. Hostel Occupancy Stacked Bar
            if (occupancyCtx && data.occupancy) {
                charts.push(new Chart(occupancyCtx, {
                    type: 'bar',
                    data: {
                        labels: data.occupancy.labels,
                        datasets: [
                            {
                                label: 'Inside Hostel',
                                data: data.occupancy.inside,
                                backgroundColor: '#10B981',
                                borderRadius: 6
                            },
                            {
                                label: 'Currently Outside',
                                data: data.occupancy.outside,
                                backgroundColor: '#F59E0B',
                                borderRadius: 6
                            }
                        ]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: { legend: { labels: { color: pal.text } } },
                        scales: {
                            x: { stacked: true, ticks: { color: pal.muted }, grid: { color: pal.grid } },
                            y: { stacked: true, beginAtZero: true, ticks: { precision: 0, color: pal.muted }, grid: { color: pal.grid } }
                        }
                    }
                }));
            }

            // 3. Priority Doughnut Chart
            if (priorityCtx && data.priorities) {
                charts.push(new Chart(priorityCtx, {
                    type: 'doughnut',
                    data: {
                        labels: data.priorities.labels,
                        datasets: [{
                            data: data.priorities.data,
                            backgroundColor: ['#EF4444', '#F59E0B', '#10B981'],
                            borderWidth: 0
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: { legend: { position: 'bottom', labels: { color: pal.text, padding: 14 } } },
                        cutout: '68%'
                    }
                }));
            }

            // 4. Mess Ratings Distribution
            if (messRatingCtx && data.ratings) {
                charts.push(new Chart(messRatingCtx, {
                    type: 'bar',
                    data: {
                        labels: data.ratings.labels,
                        datasets: [{
                            label: 'Student Reviews',
                            data: data.ratings.data,
                            backgroundColor: '#6366F1',
                            borderRadius: 6
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: { legend: { display: false, labels: { color: pal.text } } },
                        scales: {
                            x: { ticks: { color: pal.muted }, grid: { color: pal.grid } },
                            y: { beginAtZero: true, ticks: { precision: 0, color: pal.muted }, grid: { color: pal.grid } }
                        }
                    }
                }));
            }
        })
        .catch(err => console.error("Could not fetch metrics data for charts:", err));
});
