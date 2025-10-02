from frappe import _

def get_data():
    return [
        {
            "module_name": "RQ Dashboard",
            "color": "grey",
            "icon": "octicon octicon-dashboard",
            "type": "link",
            "link": "/rq-dashboard",
            "label": _("RQ Dashboard"),
            "description": _("Monitor background jobs and queues")
        }
    ]