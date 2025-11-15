# **Dynamic Enterprise Suite (DES) - Project Blueprint (Self-Hosted Edition)**

## **1. Project Overview and Goal**

The Dynamic Enterprise Suite (DES) is a highly adaptable, self-hosted, role-based organizational management system. It combines CRM, HRM, and ERP functionalities into a single application that a business can run on its own local computer with zero technical setup.

Its core value is **simplicity and ownership**. The system is delivered as a desktop application (built with PyQt5) that manages a powerful underlying Django web server. This allows non-technical users to deploy and manage their own BI dashboard without needing a dedicated server, cloud subscription, or command-line knowledge.

**Target Audience:** Small to medium-sized businesses requiring adaptable, private, and professional software with distinct user permissions.

**Architecture Stack:**

*   **Desktop GUI Manager:** PyQt5 (for managing the server and user settings).
*   **Backend:** Django (for web framework, business logic, and API).
*   **Database:** SQLite (default, for simplicity) with an option for PostgreSQL (for advanced features like JSONB).
*   **Frontend:** Django Templates with standard HTML/CSS/JavaScript.
*   **Styling:** Standard CSS, with plans for Tailwind CSS.

## **2. Core Architecture: The "Dashboard in a Box" Model**

The application's architecture is split into two key parts: the user-facing desktop manager and the web application it controls.

### **2.1. The PyQt Server Manager**

This is the main entry point for the user. It is a simple desktop application with the following responsibilities:
*   **Server Control:** Provides "Start," "Stop," and "Restart" buttons for the local Django server.
*   **Easy Access:** A "Launch Dashboard" button opens the web interface in the user's default browser.
*   **Configuration:** Allows the user to set the server IP and port, which are saved locally in `server_config.txt`.
*   **Superuser Management:** Includes a simple form to create the initial administrator account.

### **2.2. The Django Backend**

This is the core web application providing all the business logic and data persistence.
*   **Dynamic Configuration:** A Django model (`crm_app.models.Config`) stores global settings like enabled modules (`attendanceEnabled`, `taskModuleEnabled`), application title, and dark mode preference. These are controlled by the administrator in the web dashboard.

## **3. User Roles and Dashboards**

The system features two primary roles, managed by Django's built-in authentication system.

### **3.1. Administrator Dashboard (Role: `is_superuser`)**

**Primary View:** System Control Panel and Global Analytics.

| Feature Area | Functions & Details | Visibility Condition (in Template) |
| :--- | :--- | :--- |
| **Dynamic Configuration** | Toggles for all features stored in the `Config` model. Changes are saved via a POST request. | `{% if user.is_superuser %}` |
| **User Management** | View all registered users (`User.objects.all()`). | `{% if user.is_superuser %}` |
| **Global Data Review** | View and manage data for all employees (e.g., attendance, tasks). | `{% if user.is_superuser %}` |

### **3.2. Employee Dashboard (Role: standard user)**

**Primary View:** Personal productivity and HR features.

| Feature Area | Functions & Details | Visibility Condition (in Template) |
| :--- | :--- | :--- |
| **Attendance Clock** | Clock-In/Clock-Out functionality, creating `Attendance` records. | `{% if config.attendanceEnabled %}` |
| **Personal Task Board** | Displays `Task` objects filtered by the employee's user profile. | `{% if config.taskModuleEnabled %}` |
| **Salary/Payroll View** | Displays calculated salary based on logged hours. | `{% if config.salaryModuleEnabled %}` |
| **User Profile** | Displays the user's own information. | `{% if user.is_authenticated %}` |

## **4. Key Functional Modules (Django Models)**

All data is stored locally in the `db.sqlite3` database file, using the following Django models defined in `crm_app/models.py`:

*   **`Config`**: A singleton model for global application settings.
*   **`UserProfile`**: A one-to-one extension of the Django `User` model to store extra information like `jobField`.
*   **`Attendance`**: Stores clock-in/out records, linked to a `User`.
*   **`Task`**: Stores tasks, which can be assigned to a `User` and filtered by `jobField`.

## **5. UI/UX Standards and Aesthetics**

The frontend provides a professional and responsive experience using standard web technologies.

*   **Visual Design:** A clean, professional color palette with a focus on readability.
*   **Layout:** Responsive layout using standard CSS or a framework like Bootstrap/Tailwind.
*   **Dark/Light Mode:** The theme is controlled by the `darkMode` boolean in the `Config` model. A `dark-mode` class is applied to the `<body>` tag in `base.html` to switch CSS variables.
*   **Interactivity:** Achieved through standard JavaScript and potentially libraries like HTMX or Alpine.js to enhance Django templates without a full SPA framework.

## **6. Implementation Checklist**

1.  **Django Project Setup:** Initialize the Django project, `crm_app`, and configure `settings.py`.
2.  **Model Definition:** Define and migrate the `Config`, `UserProfile`, `Attendance`, and `Task` models.
3.  **PyQt GUI Development:** Build the `ServerManager` GUI to handle starting/stopping the server and managing configuration.
4.  **Core Views & Templates:** Create the login page, admin dashboard, and employee dashboard views and templates.
5.  **Dynamic Configuration:** Implement the `update_config` view to allow the admin to modify the application's features in real-time.
6.  **Dashboard Customization:**
    *   Integrate a JavaScript grid layout library (e.g., Gridstack.js) into the Django templates.
    *   Use a `JSONField` in a new `DashboardLayout` model to store widget positions and configurations.
    *   Create a DRF API endpoint to save and load layout configurations.
7.  **Data Abstraction Layer:** Build a "Data Sources" module to allow admins to connect and map data from external sources (like CSVs or APIs) to internal dashboard widgets.