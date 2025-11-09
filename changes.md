# Project Changes Log

This document summarizes the significant modifications made to the `self_hosting_crm` project.

## KPI Widget & Data Display

*   **Data Source Connection:**
    *   Added a `ForeignKey` from the `DashboardWidget` model to the `DataSource` model, allowing widgets to be linked to a data source.
    *   Updated the API and Serializer to handle the new `data_source` relationship.
*   **Enhanced Configuration Modal:**
    *   Integrated the Papa Parse library to parse CSV files in the browser.
    *   The widget configuration modal now dynamically fetches the headers from a selected CSV file and populates a "Column" dropdown.
    *   Added an "Aggregation" dropdown with "Count" and "Sum" options.
    *   The selected column and aggregation are now saved to the widget's `config` JSON field.
*   **Live Data Rendering:**
    *   Implemented a `renderAllWidgets` JavaScript function that runs on page load.
    *   This function fetches the CSV data for each configured widget, performs the selected calculation (Count or Sum), and displays the final value in the widget, completing the data display loop.

## Dynamic Dashboard & Project Pivot

*   **Strategic Pivot to Self-Hosted Model:**
    *   Updated `blueprint_self_hosting.md` and created `new_update.md` to reflect a fundamental shift from a multi-tenant cloud service to a "self-hosted BI dashboard in a box."
    *   The new architecture centers on the PyQt5 GUI as the end-user product for managing a local, single-tenant Django server.

*   **Dynamic Dashboard Layout Implementation:**
    *   Created a `requirements.txt` file and added `djangorestframework` to support API development.
    *   Added a `.gitignore` file to exclude `venv`, `db.sqlite3`, and `__pycache__` directories from version control.
    *   Defined a new `DashboardWidget` model in `crm_app/models.py` to store user-specific widget layouts (position, size, type).
    *   Created a REST API endpoint (`/api/widgets/`) for fetching and saving dashboard layouts. This includes a `DashboardWidgetSerializer` and an `APIView` in `crm_app/views.py`.
    *   Separated API URLs into `crm_app/api_urls.py` for better code organization.
    *   Integrated `Gridstack.js` into the Admin Dashboard (`admin_dashboard.html`). The dashboard now features a drag-and-drop grid where widget layouts are loaded from and saved to the backend, persisting between sessions.

## Initial Setup (Django & PyQt)

*   **Project Initialization:**
    *   Created a Python virtual environment (`venv`).
    *   Installed Django and PyQt5.
    *   Created a Django project (`des_project`) and an application (`crm_app`).
    *   Configured `settings.py` to include `crm_app`, set up `STATIC_URL`, `STATICFILES_DIRS`, and `TEMPLATES['DIRS']`.
    *   Created `static/` and `templates/` directories at the project root.
    *   Created `templates/base.html` and `static/css/style.css`.
    *   Configured project-level `urls.py` to include `crm_app` URLs and Django's built-in login/logout.

*   **Django Models:**
    *   Defined `Config`, `UserProfile`, `Attendance`, and `Task` models in `crm_app/models.py`.
    *   Generated and applied database migrations.

*   **Django Views & Templates:**
    *   Implemented `home_view`, `admin_dashboard`, `employee_dashboard`, and `update_config` views in `crm_app/views.py`.
    *   Created `templates/registration/login.html` for authentication.
    *   Created `crm_app/templates/crm_app/admin_dashboard.html` and `crm_app/templates/crm_app/employee_dashboard.html`.
    *   Configured `crm_app/urls.py`.

*   **PyQt Desktop GUI (`desktop_gui/main.py`):**
    *   Created `desktop_gui/` directory and `main.py`.
    *   Implemented server start/stop functionality for the Django development server.
    *   **Fixed `SyntaxError` and `ModuleNotFoundError`** in the superuser creation script by correctly setting `PROJECT_ROOT` and adding it to `sys.path`.

## Feature Enhancements (PyQt GUI)

*   **Automated Superuser Creation:**
    *   Added input fields (username, email, password) and a "Create Superuser" button.
    *   Implemented a method to create a superuser non-interactively by running a temporary Django script.
    *   **Fixed `SyntaxError` related to duplicate `except` block.**

*   **Conditional Superuser Tools Display:**
    *   Added a "Show Superuser Tools" button to toggle the visibility of the superuser creation section.

*   **Launch Web CRM Button:**
    *   Added a "Launch Web CRM" button to open the web application in the default browser.
    *   Enabled/disabled the button based on server status.

*   **Copy Web CRM URL Button:**
    *   Added a "Copy Web CRM URL" button to copy the web application's URL to the clipboard.
    *   Enabled/disabled the button based on server status.

*   **Configurable Server IP and Port:**
    *   Added input fields for "Server IP" and "Server Port".
    *   Implemented persistence for these settings using `server_config.txt`.
    *   Updated server start, launch, and copy URL functions to use these custom settings.
    *   **Added a warning message** when saving settings if the server is running, indicating a restart is required.

## Dark Mode Implementation

*   **Web Application Dark Mode:**
    *   Updated `static/css/style.css` with CSS variables for light and dark themes.
    *   Modified `templates/base.html` to conditionally apply a `dark-mode` class to the `<body>` tag based on the `Config` model's `darkMode` setting (controlled via Admin dashboard).

*   **PyQt GUI Dark Mode:**
    *   Added a "Enable Dark Mode (GUI)" checkbox.
    *   Implemented persistence for this preference in `server_config.txt`.
    *   Defined `DARK_MODE_QSS` for dark theme styling.
    *   Implemented `toggle_gui_dark_mode` to apply/clear the QSS based on the checkbox state.
    *   **Fixed `NameError` for `QCheckBox` import.**

## Pending Items

*   **Tailwind CSS Integration:** Blocked due to persistent `npm` environment issues. This would require manual intervention from the user.
*   Further implementation of blueprint features (e.g., detailed attendance, salary calculation, task management logic).
