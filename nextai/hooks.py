app_name = "nextai"
app_title = "NextAI"
app_publisher = "Hybrowlabs Technologies"
app_description = "AI-powered Next-Generation ERP Module"
app_email = "info@hybrowlabs.com"
app_license = "Prop"

after_install = "nextai.install.after_install"

app_include_js = [
    "add_to_funnel.bundle.js",
    "chatnext-app.bundle.js",
    "/assets/nextai/js/custom_frappe_ui_form_override-v3.js",
    "/assets/nextai/js/add_approve_reject_button.js",
    "/assets/nextai/js/chatnext_assistant_multi_actions_2.js",
    "/assets/nextai/js/scanner/index.js",
    "/assets/nextai/js/send_to_whatsapp.js",
    "/assets/nextai/js/record_screen.js",
    # "/assets/nextai/js/audio_record.js",
    # "https://formio.github.io/formio.js/dist/formio.full.js",
    # "https://formio.github.io/formio.js/app/bootstrap/js/bootstrap.min.js",
]

app_include_css = [
    "https://stackpath.bootstrapcdn.com/font-awesome/4.7.0/css/font-awesome.min.css",
    "https://cdn.form.io/formiojs/formio.full.min.css",
    "/assets/nextai/css/custom.css",
    "/assets/nextai/node_modules/chatnext-ui/dist/index.css",
    "/assets/nextai/assets/css/custom.css",
]
# sites/assets/nextai/node_modules/chatnext/dist/assets/js/index.js

fixtures = [
    {
        "doctype": "Custom Field",
        "or_filters": [
            ["Custom Field", "module", "=", "WhatsApp Business API Integration"],
            ["Custom Field", "module", "=", "Form Builder"],
            ["Custom Field", "dt", "=", "User"],
            ["Custom Field", "dt", "=", "Contact"],
            ["Custom Field", "dt", "=", "Lead"],
            ["Custom Field", "module", "=", "Nextai"]
        ],
    },
    {
        "doctype": "Funnel Node",
        "filters": {
            "module": "Nextai"
        }
    },
    {
        "doctype": "Notification",
        "filters": {
            "document_type": "ToDo"
        }
    },
    {
        "doctype": "Role",
        "or_filters": [
            ["Role", "name", "=", "Chatnext AI User"],
            ["Role", "name", "=", "Funnel Admin"],
            ["Role", "name", "=", "Funnel Manager"],
        ],
    },
    {
        "doctype": "DocType Permission Level"
    }
]

override_doctype_class = {
    "Contact": "nextai.whatsapp_business_api_integration.overides.contact.CustomContact"
}

doctype_js = {
    # "Web Form": "nextai/client_scripts/web_form.js",
    "Lead": "nextai/client_scripts/lead.js",
    "User": "public/js/session_script.js",
    "Whatsapp Settings": "nextai/client_scripts/whatsapp_settings_form.js",
    "Notice": "public/js/notice.js",
}

doctype_list_js = {
    "Lead": "public/js/list/lead_list.js",
    "Notice": "public/js/notice_list.js",
}

permission_query_conditions = {
    "Contact": "nextai.nextai.doctype.contact_access.contact_access.contact_query",
    "WhatsApp Message": "nextai.nextai.doctype.contact_access.contact_access.whatsapp_message_query",
    "Funnel": "nextai.funnel.doctype.funnel.funnel_permission.funnel_list_query",
    "*": "nextai.doctype_permission.utils.get_doctype_permission",
    "ToDo": "nextai.permissions.todo_permissions.get_permission_query_conditions",
}

has_permission = {
    "Funnel": "nextai.funnel.doctype.funnel.funnel_permission.check_funnel_read_permission",
    # "*": "nextai.doctype_permission.utils.has_permission",
    "ToDo": "nextai.permissions.todo_permissions.has_permission",
}

after_migrate = "nextai.migration.after_migrate"

# Includes in <head>
# ------------------


# include js, css files in header of web template
# web_include_css = "/assets/nextai/css/nextai.css"
web_include_js = "web-app.bundle.js"

web_include_css = [
    "https://stackpath.bootstrapcdn.com/font-awesome/4.7.0/css/font-awesome.min.css",
    "https://cdn.form.io/formiojs/formio.full.min.css",
    "/assets/nextai/css/custom.css",
    "/assets/nextai/node_modules/chatnext-ui/dist/index.css",
    "/assets/nextai/assets/css/custom.css",
]
# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "nextai/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"Lead" : ["nextai/client_scripts/client_script.js"]}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "nextai.utils.jinja_methods",
# 	"filters": "nextai.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "nextai.install.before_install"
# after_install = "nextai.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "nextai.uninstall.before_uninstall"
# after_uninstall = "nextai.uninstall.after_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "nextai.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
# 	"ToDo": "custom_app.overrides.CustomToDo"
# }

# Document Events
# ---------------
# Hook on document methods and events

doc_events = {
    "*": {
        # will run after any DocType record is inserted into database
        "after_insert": "nextai.funnel.doctype.funnel_task.triggers.on_doctype_events.on_trigger_doc_events",
        "on_update": [
            "nextai.funnel.doctype.funnel_task.triggers.on_doctype_events.on_trigger_doc_events",
            "nextai.funnel.doctype.funnel_task.awaiting_actions.chatnext_assistant_multi_actions.restrict_modification_on_approval_pending"
        ],
        "after_delete": "nextai.funnel.doctype.funnel_task.triggers.on_doctype_events.on_trigger_doc_events",
        "after_cancel": "nextai.funnel.doctype.funnel_task.triggers.on_doctype_events.on_trigger_doc_events",
        "on_submit": "nextai.funnel.doctype.funnel_task.triggers.on_doctype_events.on_trigger_doc_events",
        "before_update_after_submit": "nextai.funnel.doctype.funnel_task.triggers.on_doctype_events.on_trigger_doc_events",
        "on_update_after_submit": "nextai.funnel.doctype.funnel_task.triggers.on_doctype_events.on_trigger_doc_events",
    },
    "Notification Log": {
        "after_insert": "nextai.nextai.doc_events.notification_log.after_insert"
    },
    "WhatsApp Message": {
        "after_insert": "nextai.funnel.doctype.funnel_task.triggers.whatsapp_trigger.on_new_whatsapp_message_created"
    },
    "Communication": {
        "after_insert": "nextai.funnel.doctype.funnel_task.triggers.email_trigger.on_new_email_created",
        "on_update": "nextai.funnel.doctype.funnel_task.triggers.email_trigger.on_new_email_updated",
    },
    "CN PW Whatsapp Message": {
        "after_insert": "nextai.funnel.doctype.funnel_task.triggers.personal_whatsapp_trigger.on_new_whatsapp_message"
    },
    "ToDo": {
        "before_save": "nextai.todo.set_task_list",
        "after_insert": ["nextai.todo.calculate_unit"],
        "on_update": "nextai.todo.create_repeat_event"
    }
}

# Scheduled Tasks
# ---------------
# scheduler_events = {

#     "cron": {
#         "* * * * *": [
#             "nextai.cron.cron_job"
#         ]
#     }
# }

scheduler_events = {
    "cron": {
        "* * * * *": [
            # will run every minute
            "nextai.funnel.doctype.funnel_task.funnel_task.queue_execute_pending_tasks",
            "nextai.funnel.doctype.funnel_task.triggers.on_cron_trigger.every_minute",
            "nextai.whatsapp_business_api_integration.doctype.whatsapp_message.whatsapp_message.send_scheduled_messages",
            "nextai.nextai.doctype.chatnext_bulk_action.chatnext_bulk_action.every_minute",
            "nextai.personal_whatsapp_integration.doctype.cn_pw_whatsapp_message.cn_pw_whatsapp_message.send_scheduled_message",
        ],
        "*/30 * * * *": [
            # will run every 30 minutes
            "nextai.personal_whatsapp_integration.doctype.cn_pw_whatsapp_session.cn_pw_whatsapp_session.sync_whatsapp_session_with_waha"
        ]
    },
    "all": [
        "nextai.nextai.doctype.field_value_update_applicablity.field_value_update_applicablity.apply_field_updates"
    ],
    "hourly": [
        "nextai.funnel.doctype.funnel_task.triggers.on_cron_trigger.every_hour",
        "nextai.nextai.doctype.chatnext_settings.chatnext_settings.clear_funnel_tasks"
    ],
    "daily": [
        "nextai.funnel.doctype.funnel_task.triggers.on_cron_trigger.every_day",
        "nextai.nextai.doctype.notice.notice.auto_expire_notices"
    ],
    "weekly": [
        "nextai.funnel.doctype.funnel_task.triggers.on_cron_trigger.every_week"
    ],
    "monthly": [
        "nextai.funnel.doctype.funnel_task.triggers.on_cron_trigger.every_month"
    ],
}

# scheduler_events = {
# 	"all": [
# 		"nextai.tasks.all"
# 	],
# 	"daily": [
# 		"nextai.tasks.daily"
# 	],
# 	"hourly": [
# 		"nextai.tasks.hourly"
# 	],
# 	"weekly": [
# 		"nextai.tasks.weekly"
# 	],
# 	"monthly": [
# 		"nextai.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "nextai.install.before_tests"

# Overriding Methods
# ------------------------------

# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "nextai.event.get_events"
# }

# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "nextai.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]


# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"nextai.auth.validate"
# ]
website_route_rules = [
    {"from_route": "/chatnextwidget/<path:app_path>", "to_route": "chatnextwidget"},
]
