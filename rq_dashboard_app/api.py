import frappe
from frappe import _
import time

@frappe.whitelist()
def create_test_jobs():
    """Create some test jobs to populate the dashboard"""
    
    if "System Manager" not in frappe.get_roles():
        frappe.throw(_("Insufficient permissions"), frappe.PermissionError)
    
    # Create jobs in different queues
    jobs_created = []
    
    # Short queue - quick jobs
    for i in range(5):
        job = frappe.enqueue(
            method='rq_dashboard_app.rq_dashboard_app.api.test_short_job',
            queue='short',
            timeout=300,
            job_name=f'test_short_job_{i}',
            now=False,
            i=i
        )
        jobs_created.append(f"Short job {i}: {job.id if hasattr(job, 'id') else 'queued'}")
    
    # Default queue - normal jobs
    for i in range(5):
        job = frappe.enqueue(
            method='rq_dashboard_app.rq_dashboard_app.api.test_default_job',
            queue='default',
            timeout=600,
            job_name=f'test_default_job_{i}',
            now=False,
            i=i
        )
        jobs_created.append(f"Default job {i}: {job.id if hasattr(job, 'id') else 'queued'}")
    
    # Long queue - long running jobs
    for i in range(3):
        job = frappe.enqueue(
            method='rq_dashboard_app.rq_dashboard_app.api.test_long_job',
            queue='long',
            timeout=1800,
            job_name=f'test_long_job_{i}',
            now=False,
            i=i
        )
        jobs_created.append(f"Long job {i}: {job.id if hasattr(job, 'id') else 'queued'}")
    
    # Create a job that will fail
    job = frappe.enqueue(
        method='rq_dashboard_app.rq_dashboard_app.api.test_failing_job',
        queue='default',
        timeout=300,
        job_name='test_failing_job',
        now=False
    )
    jobs_created.append(f"Failing job: {job.id if hasattr(job, 'id') else 'queued'}")
    
    return {
        "message": "Test jobs created successfully",
        "jobs": jobs_created,
        "note": "Make sure workers are running: bench worker --queue short default long"
    }


def test_short_job(i):
    """A short test job"""
    frappe.logger().info(f"Running short job {i}")
    time.sleep(2)
    frappe.logger().info(f"Short job {i} completed")
    return f"Short job {i} completed"


def test_default_job(i):
    """A default test job"""
    frappe.logger().info(f"Running default job {i}")
    time.sleep(5)
    frappe.logger().info(f"Default job {i} completed")
    return f"Default job {i} completed"


def test_long_job(i):
    """A long test job"""
    frappe.logger().info(f"Running long job {i}")
    time.sleep(10)
    frappe.logger().info(f"Long job {i} completed")
    return f"Long job {i} completed"


def test_failing_job():
    """A job that will fail"""
    frappe.logger().info("Running failing job")
    time.sleep(1)
    raise Exception("This is a test error to demonstrate failed jobs")