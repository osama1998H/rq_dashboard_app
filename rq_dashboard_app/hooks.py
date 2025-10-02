from . import __version__ as app_version

app_name = "rq_dashboard_app"
app_title = "RQ Dashboard"
app_publisher = "Osama Muhammed"
app_description = "RQ Dashboard Integration for Frappe"
app_email = "osamamoh890@gmail.com"
app_license = "mit"

# Includes in <head>
# ------------------

app_include_css = "/assets/rq_dashboard_app/css/rq_dashboard.css"
app_include_js = "/assets/rq_dashboard_app/js/rq_dashboard.js"

# Website Route Rules
# -------------------

website_route_rules = [
    {"from_route": "/rq-dashboard/<path:path>", "to_route": "rq-dashboard/index"},
    {"from_route": "/rq-dashboard", "to_route": "rq-dashboard/index"},
]

# Desktop Icons
# -------------

# Add to desk
# ------------

# Adds the module to desk
# modules = ["RQ Dashboard"]

# Add to Desk Sidebar
# -------------------

standard_portal_menu_items = []

# Add Navbar item
# ---------------

# This adds a link to the navbar
# navbar_items = [
#     {
#         "item_label": "RQ Dashboard",
#         "item_type": "Route",
#         "route": "/rq-dashboard",
#         "is_standard": 1
#     }
# ]