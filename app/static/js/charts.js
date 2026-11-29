/**
 * HOSTELHIVE CHART.JS DATA DASHBOARDS
 */

document.addEventListener('DOMContentLoaded', function () {
    const complaintStatusCtx = document.getElementById('complaintStatusChart');
    const occupancyCtx = document.getElementById('hostelOccupancyChart');
    const priorityCtx = document.getElementById('priorityDistributionChart');
    const messRatingCtx = document.getElementById('messRatingChart');

    if (!complaintStatusCtx && !occupancyCtx && !priorityCtx && !messRatingCtx) return;

    fetch('/reports/api/metrics')
        .then(res => res.json())
        .then(data => {
            // 1. Complaint Category Bar Chart
            if (complaintStatusCtx && data.categories) {
                new Chart(complaintStatusCtx, {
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
                        plugins: { legend: { display: false } },
                        scales: { y: { beginAtZero: true, ticks: { precision: 0 } } }
                    }
                });
            }

            // 2. Hostel Occupancy Stacked Bar
            if (occupancyCtx && data.occupancy) {
                new Chart(occupancyCtx, {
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
                        scales: { x: { stacked: true }, y: { stacked: true, beginAtZero: true, ticks: { precision: 0 } } }
                    }
                });
            }

            // 3. Priority Doughnut Chart
            if (priorityCtx && data.priorities) {
                new Chart(priorityCtx, {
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
                        plugins: { legend: { position: 'bottom' } },
                        cutout: '68%'
                    }
                });
            }

            // 4. Mess Ratings Distribution
            if (messRatingCtx && data.ratings) {
                new Chart(messRatingCtx, {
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
                        plugins: { legend: { display: false } },
                        scales: { y: { beginAtZero: true, ticks: { precision: 0 } } }
                    }
                });
            }
        })
        .catch(err => console.error("Could not fetch metrics data for charts:", err));
});
