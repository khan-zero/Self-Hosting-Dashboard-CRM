

# **Self-Hosted Dashboard Project Update: Strategic & Architectural Mandate**

This document summarizes the core value proposition and technical requirements to transform the current Django application into a successful, fully customizable, self-hosted Business Intelligence (BI) engine. The new vision prioritizes ease of use for non-technical users by delivering the entire system as a simple desktop application.

## **1. The Core Problem & Success Mandate**

Small and medium-sized businesses lack access to powerful BI tools without the cost and complexity of dedicated servers or cloud-based subscriptions. The project's goal is to bridge this gap.

| Component | Goal | Metric of Success |
| :--- | :--- | :--- |
| **Value Proposition** | Empower businesses to make data-driven decisions by providing a powerful BI tool that runs on their existing hardware. | High adoption and satisfaction among non-technical users; successful data integration from common small business sources (e.g., CSV files, accounting software APIs). |
| **Simplicity** | Eliminate the technical barriers to hosting a web application. | A user can download, install, and run their dashboard in under 5 minutes with zero command-line interaction. |
| **Customization** | Allow users to control layout, widgets, and data filters completely. | Dynamic persistence of user-defined dashboard configurations in the local database. |

## **2. Strategic Value Proposition: The "BI Dashboard in a Box"**

The project's success rests on delivering a standalone, user-friendly product that solves key business pain points:

*   **Zero-Cost Hosting:** By leveraging the user's own PC, it eliminates the need for recurring server fees, making powerful BI accessible to everyone.
*   **Data Ownership & Privacy:** All data remains on the user's machine, ensuring maximum privacy and security.
*   **Eliminating Low-Value Labor:** Provides standardized executive reporting, reducing the need for manual report creation in spreadsheets.
*   **Real-Time Proactivity:** Overcomes the "latency trap" of static reports by providing continuously refreshed data streams from local or connected sources.
*   **Data Trust and Alignment:** Serves as the single source of truth for the business, displayed on a dashboard that acts as a "monument to what matters."

## **3. Core Architectural Requirements (Django & PyQt)**

The architecture is designed around a single-tenant, self-hosted model managed by a desktop GUI.

### **A. Deployment & Execution Model: The PyQt Manager**

The core of the product experience is the PyQt desktop application.

*   **Function:** It acts as the user-facing installer, launcher, and manager for the underlying Django web server. The user interacts with a simple GUI, not a terminal.
*   **Process:**
    1.  User launches the PyQt application.
    2.  The GUI provides "Start Server" and "Stop Server" buttons.
    3.  Clicking "Start" runs the `manage.py runserver` command in a hidden background process.
    4.  The GUI provides a "Launch Dashboard" button that opens the user's default web browser to the local server address (e.g., `http://127.0.0.1:8000`).
*   **Persistence:** Server configuration (IP, port) and GUI preferences (e.g., dark mode) are saved in a simple `server_config.txt` file.

### **B. The Semantic Abstraction Layer (SAL) for a Single Tenant**

While multi-tenancy is removed, data universality is still key for a single business that uses multiple data sources.

*   **Function:** The SAL will serve as an interface to connect the dashboard's visualization logic with varied data sources *within the business* (e.g., local CSV files, external APIs like QuickBooks or Google Analytics).
*   **Process:** The admin dashboard will include a "Data Sources" section where a user can configure connections and map fields from their sources to the platform's standardized KPIs (e.g., mapping a "SalesAmount" column from a CSV to the internal "Revenue" metric).

### **C. Dynamic Customization and Functionality**

To enable full customization, the UI state must be persisted dynamically in the backend.

| Feature | Technical Implementation |
| :--- | :--- |
| **Layout Persistence** | Use Django models with a PostgreSQL **JSONField/JSONB** (or SQLite's JSON support) to store complex UI state (e.g., widget x, y, w, h coordinates, size, and index order). |
| **Widget Configuration** | The JSONField should also store widget-specific settings (chart type, data source ID, metrics, and user-defined filters). |
| **Dynamic Querying** | Implement a single, generic API endpoint (e.g., using Django Rest Framework) that accepts a JSON configuration payload. The view will dynamically parse this to construct and execute the precise ORM query against the local database. |
| **Front-End Design** | The web frontend will use a responsive grid layout library (e.g., Gridstack.js or a similar vanilla JS library) to enable drag-and-drop, resizing, and automatic mobile-responsiveness for dashboard widgets. |

## **4. Design Principles: Overcoming "Plainness"**

To ensure user engagement and maximize utility, the design must prioritize clarity and storytelling:

*   **Clarity Over Clutter:** Avoid analysis overwhelm. Implement the "less is more" principle by limiting the number of views to ideally two or three per dashboard.
*   **Actionable Hierarchy:** Utilize visual hierarchy. Place the most critical data (big, bold KPI numbers) prominently (top-left). The dashboard must support a **tiered information model**, guiding the user from *monitoring* (what is happening) to *diagnosis* (why it is happening) through interactive drill-downs.
*   **Data Storytelling:** Design the flow to tell a coherent story, simplifying complex numbers into a meaningful message that anticipates user questions and guides them to an actionable conclusion.