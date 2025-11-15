# Project Refactoring & UI Overhaul - 2025-11-15

A major refactoring and feature implementation session was completed.

## Key Changes:

### 1. Project Reorganization
- The entire project structure was reorganized for clarity and separation of concerns.
- Core Django application moved into the `dj_back/` directory.
- PyQt desktop application isolated in `desktop_gui/`.
- Project documentation and markdown files moved to a new `documents/` directory.

### 2. New Frontend Integration
- A new, modern frontend theme ("Argon Dashboard 2 Tailwind") has been fully integrated.
- Static assets (CSS, JS, images) are now served correctly by Django.
- The following pages have been converted into Django templates and are now functional:
    - Dashboard
    - Login
    - Profile
    - Tables
    - Billing
- A `base.html` template was created to ensure a consistent layout across all pages.
- Custom CSS was added for specific styling requirements on the Billing page.

### 3. Desktop GUI Enhancements
- **Theme Engine:**
    - Implemented a new, consistent light theme to match the aesthetic of the existing dark theme.
    - Replaced the settings checkbox with a prominent toggle button at the top of the window for easy switching between Light and Dark modes.
    - The selected theme is now saved and persists across application launches.
- **Error Handling:**
    - Implemented a user-friendly error notification system.
    - Instead of showing a full traceback, a simple popup now displays only the error type.
    - The popup includes a "Search Online" button to help with debugging.
    - The full, timestamped error details are now automatically saved to `error.log`.
- **Optimizations:**
    - The "Create Superuser" feature was refactored to use Django's non-interactive management commands directly, removing the need for temporary scripts.

### 4. Bug Fixes & Stability
- Resolved multiple `TemplateDoesNotExist` and `TemplateSyntaxError` exceptions that occurred during development.
- Fixed broken views after initial frontend file deletion.
- Ensured the database was correctly migrated and all necessary tables were created.