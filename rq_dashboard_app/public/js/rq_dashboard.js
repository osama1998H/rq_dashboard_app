frappe.provide('rq_dashboard');

$(document).ready(function() {
    rq_dashboard.show_jobs = function(queue_name, status) {
        const container = document.querySelector('.jobs-container');
        const title = document.getElementById('jobs-title');
        const jobsList = document.getElementById('jobs-list');
        
        if (!container || !title || !jobsList) return;
        
        title.textContent = `${queue_name.toUpperCase()} - ${status.toUpperCase()} Jobs`;
        container.style.display = 'block';
        jobsList.innerHTML = '<div class="text-center"><i class="fa fa-spinner fa-spin"></i> Loading...</div>';
        
        frappe.call({
            method: 'rq_dashboard_app.www.rq-dashboard.index.get_jobs',
            args: {
                queue_name: queue_name,
                status: status
            },
            callback: function(r) {
                if (r.message && r.message.length > 0) {
                    let html = '';
                    r.message.forEach(job => {
                        html += `
                            <div class="job-item">
                                <div class="job-header">
                                    <div>
                                        <div class="job-func">${job.func_name || 'Unknown'}</div>
                                        <div class="job-id">ID: ${job.id}</div>
                                        <div class="job-time">
                                            Created: ${job.created_at || 'N/A'} | 
                                            Started: ${job.started_at || 'N/A'} | 
                                            Status: ${job.status}
                                        </div>
                                    </div>
                                    <div class="job-actions">
                                        ${status === 'failed' ? `
                                            <button class="btn btn-xs btn-primary" onclick="rq_dashboard.requeue_job('${queue_name}', '${job.id}')">
                                                <i class="fa fa-repeat"></i> Requeue
                                            </button>
                                        ` : ''}
                                        <button class="btn btn-xs btn-danger" onclick="rq_dashboard.delete_job('${queue_name}', '${job.id}')">
                                            <i class="fa fa-trash"></i> Delete
                                        </button>
                                    </div>
                                </div>
                                ${job.exc_info ? `<div class="job-error">${job.exc_info}</div>` : ''}
                            </div>
                        `;
                    });
                    jobsList.innerHTML = html;
                } else {
                    jobsList.innerHTML = '<div class="text-muted text-center">No jobs found</div>';
                }
            }
        });
    };

    rq_dashboard.hide_jobs = function() {
        const container = document.querySelector('.jobs-container');
        if (container) {
            container.style.display = 'none';
        }
    };

    rq_dashboard.delete_job = function(queue_name, job_id) {
        frappe.confirm(
            'Are you sure you want to delete this job?',
            function() {
                frappe.call({
                    method: 'rq_dashboard_app.www.rq-dashboard.index.delete_job',
                    args: {
                        queue_name: queue_name,
                        job_id: job_id
                    },
                    callback: function(r) {
                        frappe.show_alert({message: 'Job deleted successfully', indicator: 'green'});
                        setTimeout(function() {
                            location.reload();
                        }, 1000);
                    }
                });
            }
        );
    };

    rq_dashboard.requeue_job = function(queue_name, job_id) {
        frappe.call({
            method: 'rq_dashboard_app.www.rq-dashboard.index.requeue_job',
            args: {
                queue_name: queue_name,
                job_id: job_id
            },
            callback: function(r) {
                frappe.show_alert({message: 'Job requeued successfully', indicator: 'green'});
                setTimeout(function() {
                    location.reload();
                }, 1000);
            }
        });
    };

    rq_dashboard.empty_queue = function(queue_name) {
        frappe.confirm(
            `Are you sure you want to empty the ${queue_name} queue? This will delete all jobs!`,
            function() {
                frappe.call({
                    method: 'rq_dashboard_app.www.rq-dashboard.index.empty_queue',
                    args: {
                        queue_name: queue_name
                    },
                    callback: function(r) {
                        frappe.show_alert({message: 'Queue emptied successfully', indicator: 'green'});
                        setTimeout(function() {
                            location.reload();
                        }, 1000);
                    }
                });
            }
        );
    };

    rq_dashboard.create_test_jobs = function() {
        frappe.call({
            method: 'rq_dashboard_app.rq_dashboard_app.api.create_test_jobs',
            callback: function(r) {
                if (r.message) {
                    frappe.msgprint({
                        title: 'Test Jobs Created',
                        message: r.message.note + '<br><br>Jobs will appear in the dashboard once workers process them.',
                        indicator: 'green'
                    });
                    setTimeout(function() {
                        location.reload();
                    }, 2000);
                }
            }
        });
    };

    rq_dashboard.create_test_jobs = function() {
    frappe.call({
        method: 'rq_dashboard_app.rq_dashboard_app.api.create_test_jobs',
        callback: function(r) {
            if (r.message) {
                frappe.msgprint({
                    title: 'Test Jobs Created',
                    message: r.message.note,
                    indicator: 'green'
                });
                setTimeout(function() {
                    location.reload();
                }, 2000);
            }
        }
    });
};

    // Auto refresh every 30 seconds
    if (window.location.pathname.includes('/rq-dashboard')) {
        setInterval(function() {
            location.reload();
        }, 3000);
    }
});