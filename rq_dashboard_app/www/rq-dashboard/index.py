import frappe
from frappe import _
from rq import Queue
from rq.registry import (
    FinishedJobRegistry,
    FailedJobRegistry,
    StartedJobRegistry,
    ScheduledJobRegistry,
    DeferredJobRegistry
)
from rq.job import Job
import json

no_cache = 1

def get_context(context):
    """Set up the page context"""
    context.no_cache = 1
    context.show_sidebar = False
    
    # Check if user is logged in and has permission
    if frappe.session.user == "Guest":
        frappe.throw(_("You need to be logged in to access this page"), frappe.PermissionError)
    
    # Check if user has System Manager role
    if "System Manager" not in frappe.get_roles():
        frappe.throw(_("You need System Manager role to access RQ Dashboard"), frappe.PermissionError)
    
    context.title = _("RQ Dashboard")
    
    # Get queue information
    context.queues = get_queue_stats()
    
    return context


def get_queue_stats():
    """Get statistics for all queues"""
    try:
        redis_conn = frappe.cache()._redis
        queue_names = ['default', 'long', 'short']
        queue_stats = []
        
        for queue_name in queue_names:
            q = Queue(queue_name, connection=redis_conn)
            
            # Get registries
            finished = FinishedJobRegistry(queue_name, connection=redis_conn)
            failed = FailedJobRegistry(queue_name, connection=redis_conn)
            started = StartedJobRegistry(queue_name, connection=redis_conn)
            scheduled = ScheduledJobRegistry(queue_name, connection=redis_conn)
            deferred = DeferredJobRegistry(queue_name, connection=redis_conn)
            
            queue_stats.append({
                'name': queue_name,
                'queued': len(q),
                'finished': len(finished),
                'failed': len(failed),
                'started': len(started),
                'scheduled': len(scheduled),
                'deferred': len(deferred),
                'total_jobs': len(q) + len(started)
            })
        
        return queue_stats
    except Exception as e:
        frappe.log_error(f"Error getting queue stats: {str(e)}", "RQ Dashboard Error")
        return []


@frappe.whitelist()
def get_jobs(queue_name, status='queued', start=0, length=20):
    """Get jobs from a specific queue and status"""
    if "System Manager" not in frappe.get_roles():
        frappe.throw(_("Insufficient permissions"), frappe.PermissionError)
    
    try:
        redis_conn = frappe.cache()._redis
        q = Queue(queue_name, connection=redis_conn)
        
        jobs_data = []
        
        if status == 'queued':
            job_ids = q.job_ids[start:start+length]
        elif status == 'failed':
            registry = FailedJobRegistry(queue_name, connection=redis_conn)
            job_ids = list(registry.get_job_ids())[start:start+length]
        elif status == 'finished':
            registry = FinishedJobRegistry(queue_name, connection=redis_conn)
            job_ids = list(registry.get_job_ids())[start:start+length]
        elif status == 'started':
            registry = StartedJobRegistry(queue_name, connection=redis_conn)
            job_ids = list(registry.get_job_ids())[start:start+length]
        elif status == 'scheduled':
            registry = ScheduledJobRegistry(queue_name, connection=redis_conn)
            job_ids = list(registry.get_job_ids())[start:start+length]
        else:
            job_ids = []
        
        for job_id in job_ids:
            try:
                job = Job.fetch(job_id, connection=redis_conn)
                jobs_data.append({
                    'id': job.id,
                    'func_name': job.func_name,
                    'created_at': str(job.created_at) if job.created_at else None,
                    'enqueued_at': str(job.enqueued_at) if job.enqueued_at else None,
                    'started_at': str(job.started_at) if job.started_at else None,
                    'ended_at': str(job.ended_at) if job.ended_at else None,
                    'status': job.get_status(),
                    'exc_info': job.exc_info if hasattr(job, 'exc_info') else None,
                })
            except Exception as e:
                frappe.log_error(f"Error fetching job {job_id}: {str(e)}")
                continue
        
        return jobs_data
    
    except Exception as e:
        frappe.log_error(f"Error getting jobs: {str(e)}", "RQ Dashboard Error")
        return []


@frappe.whitelist()
def delete_job(queue_name, job_id):
    """Delete a job from the queue"""
    if "System Manager" not in frappe.get_roles():
        frappe.throw(_("Insufficient permissions"), frappe.PermissionError)
    
    try:
        redis_conn = frappe.cache()._redis
        job = Job.fetch(job_id, connection=redis_conn)
        job.delete()
        return {"message": "Job deleted successfully"}
    except Exception as e:
        frappe.throw(f"Error deleting job: {str(e)}")


@frappe.whitelist()
def requeue_job(queue_name, job_id):
    """Requeue a failed job"""
    if "System Manager" not in frappe.get_roles():
        frappe.throw(_("Insufficient permissions"), frappe.PermissionError)
    
    try:
        redis_conn = frappe.cache()._redis
        registry = FailedJobRegistry(queue_name, connection=redis_conn)
        registry.requeue(job_id)
        return {"message": "Job requeued successfully"}
    except Exception as e:
        frappe.throw(f"Error requeuing job: {str(e)}")


@frappe.whitelist()
def empty_queue(queue_name):
    """Empty all jobs from a queue"""
    if "System Manager" not in frappe.get_roles():
        frappe.throw(_("Insufficient permissions"), frappe.PermissionError)
    
    try:
        redis_conn = frappe.cache()._redis
        q = Queue(queue_name, connection=redis_conn)
        q.empty()
        return {"message": f"Queue {queue_name} emptied successfully"}
    except Exception as e:
        frappe.throw(f"Error emptying queue: {str(e)}")