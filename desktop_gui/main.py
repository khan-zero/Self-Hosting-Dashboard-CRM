import sys
import subprocess
import os
from PyQt5.QtWidgets import QApplication, QWidget, QPushButton, QVBoxLayout, QLabel, QMessageBox, QLineEdit, QFormLayout, QGroupBox, QHBoxLayout
from PyQt5.QtCore import QProcess, Qt, QUrl
from PyQt5.QtGui import QDesktopServices

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

SERVER_CONFIG_FILE = os.path.join(PROJECT_ROOT, "server_config.txt")

DARK_MODE_QSS = """
QWidget {
    background-color: #2d2d2d;
    color: #f0f0f0;
}
QGroupBox {
    background-color: #3c3c3c;
    border: 1px solid #555;
    border-radius: 5px;
    margin-top: 1ex; /* leave space for title */
    font-weight: bold;
    color: #f0f0f0;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top center; /* position at top center */
    padding: 0 3px;
    background-color: #3c3c3c;
}
QPushButton {
    background-color: #555;
    color: #f0f0f0;
    border: 1px solid #777;
    border-radius: 5px;
    padding: 5px;
}
QPushButton:hover {
    background-color: #666;
}
QPushButton:pressed {
    background-color: #444;
}
QLineEdit {
    background-color: #444;
    color: #f0f0f0;
    border: 1px solid #666;
    border-radius: 3px;
    padding: 3px;
}
QLabel {
    color: #f0f0f0;
}
"""

LIGHT_MODE_QSS = """
QWidget {
    background-color: #f0f0f0;
    color: #2d2d2d;
}
QGroupBox {
    background-color: #ffffff;
    border: 1px solid #cccccc;
    border-radius: 5px;
    margin-top: 1ex; /* leave space for title */
    font-weight: bold;
    color: #2d2d2d;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top center; /* position at top center */
    padding: 0 3px;
    background-color: #ffffff;
}
QPushButton {
    background-color: #e0e0e0;
    color: #2d2d2d;
    border: 1px solid #b0b0b0;
    border-radius: 5px;
    padding: 5px;
}
QPushButton:hover {
    background-color: #d5d5d5;
}
QPushButton:pressed {
    background-color: #c0c0c0;
}
QLineEdit {
    background-color: #ffffff;
    color: #2d2d2d;
    border: 1px solid #cccccc;
    border-radius: 3px;
    padding: 3px;
}
QLabel {
    color: #2d2d2d;
}
"""

class ServerManager(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Django Server Manager")
        self.setGeometry(100, 100, 500, 450)

        self.django_process = None
        self.current_theme = 'light' # Default theme
        self.init_ui()
        self.load_server_settings()

    def init_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setAlignment(Qt.AlignTop)

        # Top bar for theme toggle
        top_bar_layout = QHBoxLayout()
        self.toggle_theme_button = QPushButton("Switch to Dark Mode")
        self.toggle_theme_button.clicked.connect(self.toggle_theme)
        top_bar_layout.addStretch()
        top_bar_layout.addWidget(self.toggle_theme_button)
        main_layout.addLayout(top_bar_layout)

        # Server Control Group
        server_group = QGroupBox("Django Server Control")
        server_layout = QVBoxLayout()
        server_layout.setAlignment(Qt.AlignCenter)

        self.status_label = QLabel("Server Status: Stopped")
        self.status_label.setStyleSheet("font-size: 16px; font-weight: bold;")
        server_layout.addWidget(self.status_label)

        self.start_button = QPushButton("Start Django Server")
        self.start_button.setStyleSheet("padding: 10px; font-size: 14px;")
        self.start_button.clicked.connect(self.start_server)
        server_layout.addWidget(self.start_button)

        self.stop_button = QPushButton("Stop Django Server")
        self.stop_button.setStyleSheet("padding: 10px; font-size: 14px;")
        self.stop_button.clicked.connect(self.stop_server)
        self.stop_button.setEnabled(False)
        server_layout.addWidget(self.stop_button)

        self.launch_web_crm_button = QPushButton("Launch Web CRM")
        self.launch_web_crm_button.setStyleSheet("padding: 10px; font-size: 14px;")
        self.launch_web_crm_button.clicked.connect(self.launch_web_crm)
        self.launch_web_crm_button.setEnabled(False)
        server_layout.addWidget(self.launch_web_crm_button)

        self.copy_url_button = QPushButton("Copy Web CRM URL")
        self.copy_url_button.setStyleSheet("padding: 10px; font-size: 14px;")
        self.copy_url_button.clicked.connect(self.copy_web_crm_url)
        self.copy_url_button.setEnabled(False)
        server_layout.addWidget(self.copy_url_button)

        # Server Settings Group
        settings_form_layout = QFormLayout()
        self.ip_input = QLineEdit("127.0.0.1")
        settings_form_layout.addRow("Server IP:", self.ip_input)

        self.port_input = QLineEdit("8000")
        settings_form_layout.addRow("Server Port:", self.port_input)

        self.save_settings_button = QPushButton("Save Server Settings")
        self.save_settings_button.clicked.connect(self.save_server_settings)
        settings_form_layout.addRow(self.save_settings_button)

        server_layout.addLayout(settings_form_layout)
        server_group.setLayout(server_layout)
        main_layout.addWidget(server_group)

        # Superuser Creation Group
        self.superuser_group = QGroupBox("Create Superuser")
        self.superuser_group.setVisible(False)
        superuser_form_layout = QFormLayout()

        self.toggle_superuser_button = QPushButton("Show Superuser Tools")
        self.toggle_superuser_button.clicked.connect(self.toggle_superuser_section)
        main_layout.addWidget(self.toggle_superuser_button)

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Enter username")
        superuser_form_layout.addRow("Username:", self.username_input)

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Enter email")
        superuser_form_layout.addRow("Email:", self.email_input)

        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("Enter password")
        superuser_form_layout.addRow("Password:", self.password_input)

        self.confirm_password_input = QLineEdit()
        self.confirm_password_input.setEchoMode(QLineEdit.Password)
        self.confirm_password_input.setPlaceholderText("Confirm password")
        superuser_form_layout.addRow("Confirm Password:", self.confirm_password_input)

        self.create_superuser_button = QPushButton("Create Superuser")
        self.create_superuser_button.setStyleSheet("padding: 10px; font-size: 14px;")
        self.create_superuser_button.clicked.connect(self.create_superuser)
        superuser_form_layout.addRow(self.create_superuser_button)
        self.superuser_group.setLayout(superuser_form_layout)
        main_layout.addWidget(self.superuser_group)

        self.setLayout(main_layout)

    def start_server(self):
        if self.django_process is None or self.django_process.state() == QProcess.NotRunning:
            self.django_process = QProcess(self)
            
            python_executable = os.path.join(PROJECT_ROOT, "venv", "bin", "python")
            manage_py_path = os.path.join(PROJECT_ROOT, "dj_back", "manage.py")

            if not os.path.exists(python_executable):
                QMessageBox.critical(self, "Error", f"Python executable not found: {python_executable}")
                return
            if not os.path.exists(manage_py_path):
                QMessageBox.critical(self, "Error", f"manage.py not found: {manage_py_path}")
                return

            ip = self.ip_input.text().strip()
            port = self.port_input.text().strip()
            if not ip or not port:
                QMessageBox.warning(self, "Input Error", "Server IP and Port cannot be empty to start the server.")
                return
            self.django_process.start(python_executable, [manage_py_path, "runserver", f"{ip}:{port}"])
            
            self.django_process.readyReadStandardOutput.connect(self.handle_stdout)
            self.django_process.readyReadStandardError.connect(self.handle_stderr)
            self.django_process.stateChanged.connect(self.handle_state_change)
            
            self.status_label.setText("Server Status: Starting...")
            self.start_button.setEnabled(False)
            self.stop_button.setEnabled(True)
        else:
            self.status_label.setText("Server Status: Already Running")

    def stop_server(self):
        if self.django_process and self.django_process.state() == QProcess.Running:
            self.django_process.terminate()
            if not self.django_process.waitForFinished(3000):
                self.django_process.kill()
            self.status_label.setText("Server Status: Stopped")
            self.start_button.setEnabled(True)
            self.stop_button.setEnabled(False)
        else:
            self.status_label.setText("Server Status: Not Running")

    def handle_stdout(self):
        data = self.django_process.readAllStandardOutput().data().decode().strip()
        if data:
            print(f"Django STDOUT: {data}")
            if "Starting development server at" in data:
                self.status_label.setText("Server Status: Running")
                QMessageBox.information(self, "Server Started", "Django development server is now running.")

    def handle_stderr(self):
        from datetime import datetime
        data = self.django_process.readAllStandardError().data().decode().strip()
        if data and ("Error" in data or "Traceback" in data):
            self.status_label.setText("Server Status: Error")
            
            # Log the full error
            log_file = os.path.join(PROJECT_ROOT, "error.log")
            with open(log_file, "a") as f:
                f.write(f"--- Error on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ---\n")
                f.write(data + "\n\n")

            # Extract the error name for the popup
            error_name = "Unknown Error"
            try:
                last_line = data.strip().split('\n')[-1]
                if ":" in last_line:
                    error_name = last_line.split(':')[0]
            except IndexError:
                pass

            # Show a user-friendly popup
            msg_box = QMessageBox()
            msg_box.setIcon(QMessageBox.Critical)
            msg_box.setWindowTitle("Server Error")
            msg_box.setText(f"An error occurred: <b>{error_name}</b>")
            msg_box.setInformativeText("The full error details have been saved to <b>error.log</b> in the project directory.")
            
            close_button = msg_box.addButton("Close", QMessageBox.RejectRole)
            search_button = msg_box.addButton("Search Online", QMessageBox.ActionRole)
            
            msg_box.exec_()
            
            if msg_box.clickedButton() == search_button:
                url = QUrl(f"https://www.google.com/search?q=django+{error_name.replace(' ', '+')}")
                QDesktopServices.openUrl(url)

    def handle_state_change(self, state):
        if state == QProcess.NotRunning:
            self.status_label.setText("Server Status: Stopped")
            self.start_button.setEnabled(True)
            self.stop_button.setEnabled(False)
            self.launch_web_crm_button.setEnabled(False)
            self.copy_url_button.setEnabled(False)
        elif state == QProcess.Running:
            self.status_label.setText("Server Status: Running")
            self.start_button.setEnabled(False)
            self.stop_button.setEnabled(True)
            self.launch_web_crm_button.setEnabled(True)
            self.copy_url_button.setEnabled(True)

    def toggle_theme(self):
        if self.current_theme == 'light':
            self.current_theme = 'dark'
            QApplication.instance().setStyleSheet(DARK_MODE_QSS)
            self.toggle_theme_button.setText("Switch to Light Mode")
        else:
            self.current_theme = 'light'
            QApplication.instance().setStyleSheet(LIGHT_MODE_QSS)
            self.toggle_theme_button.setText("Switch to Dark Mode")
        self.save_server_settings(show_message=False)

    def apply_theme(self):
        if self.current_theme == 'dark':
            QApplication.instance().setStyleSheet(DARK_MODE_QSS)
            self.toggle_theme_button.setText("Switch to Light Mode")
        else:
            QApplication.instance().setStyleSheet(LIGHT_MODE_QSS)
            self.toggle_theme_button.setText("Switch to Dark Mode")

    def load_server_settings(self):
        if os.path.exists(SERVER_CONFIG_FILE):
            with open(SERVER_CONFIG_FILE, "r") as f:
                lines = [line.strip() for line in f.readlines()]
                if len(lines) >= 3:
                    self.ip_input.setText(lines[0])
                    self.port_input.setText(lines[1])
                    self.current_theme = lines[2] if lines[2] in ['light', 'dark'] else 'light'
        self.apply_theme()

    def save_server_settings(self, show_message=True):
        ip = self.ip_input.text().strip()
        port = self.port_input.text().strip()

        if not ip or not port:
            if show_message:
                QMessageBox.warning(self, "Input Error", "Server IP and Port cannot be empty.")
            return

        if show_message:
            if self.django_process and self.django_process.state() == QProcess.Running:
                QMessageBox.warning(self, "Settings Saved (Restart Required)",
                                    "Server IP and Port settings saved. Please restart the Django server for changes to take effect.")
            else:
                QMessageBox.information(self, "Settings Saved", "Server settings saved.")

        with open(SERVER_CONFIG_FILE, "w") as f:
            f.write(f"{ip}\n")
            f.write(f"{port}\n")
            f.write(f"{self.current_theme}\n")

    def copy_web_crm_url(self):
        ip = self.ip_input.text().strip()
        port = self.port_input.text().strip()
        if not ip or not port:
            QMessageBox.warning(self, "Input Error", "Server IP and Port cannot be empty to copy the URL.")
            return
        url = f"http://{ip}:{port}/"
        QApplication.clipboard().setText(url)
        QMessageBox.information(self, "URL Copied", f"Web CRM URL ({url}) copied to clipboard!")

    def launch_web_crm(self):
        ip = self.ip_input.text().strip()
        port = self.port_input.text().strip()
        if not ip or not port:
            QMessageBox.warning(self, "Input Error", "Server IP and Port cannot be empty to launch the web CRM.")
            return
        url = f"http://{ip}:{port}/"
        QDesktopServices.openUrl(QUrl(url))

    def toggle_superuser_section(self):
        self.superuser_group.setVisible(not self.superuser_group.isVisible())
        if self.superuser_group.isVisible():
            self.toggle_superuser_button.setText("Hide Superuser Tools")
        else:
            self.toggle_superuser_button.setText("Show Superuser Tools")

    def create_superuser(self):
        username = self.username_input.text().strip()
        email = self.email_input.text().strip()
        password = self.password_input.text()
        confirm_password = self.confirm_password_input.text()

        if not username or not email or not password or not confirm_password:
            QMessageBox.warning(self, "Input Error", "All fields are required to create a superuser.")
            return

        if password != confirm_password:
            QMessageBox.warning(self, "Input Error", "Passwords do not match.")
            return

        python_executable = os.path.join(PROJECT_ROOT, "venv", "bin", "python")
        manage_py_path = os.path.join(PROJECT_ROOT, "dj_back", "manage.py")

        if not os.path.exists(python_executable):
            QMessageBox.critical(self, "Error", f"Python executable not found: {python_executable}")
            return
        if not os.path.exists(manage_py_path):
            QMessageBox.critical(self, "Error", f"manage.py not found: {manage_py_path}")
            return

        env = os.environ.copy()
        env["DJANGO_SUPERUSER_USERNAME"] = username
        env["DJANGO_SUPERUSER_EMAIL"] = email
        env["DJANGO_SUPERUSER_PASSWORD"] = password

        command = [python_executable, manage_py_path, "createsuperuser", "--no-input"]

        result = subprocess.run(
            command, env=env, capture_output=True, text=True, check=False, cwd=PROJECT_ROOT
        )

        output = result.stdout + result.stderr

        if "Superuser created successfully" in output:
            QMessageBox.information(self, "Success", f"Superuser '{username}' created successfully!")
            self.username_input.clear()
            self.email_input.clear()
            self.password_input.clear()
            self.confirm_password_input.clear()
        else:
            error_message = output if output else "An unknown error occurred."
            QMessageBox.critical(self, "Error", f"Failed to create superuser:\n{error_message}")

    def closeEvent(self, event):
        if self.django_process and self.django_process.state() == QProcess.Running:
            reply = QMessageBox.question(self, 'Quit Application',
                                         "Django server is running. Do you want to stop it before quitting?",
                                         QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            if reply == QMessageBox.Yes:
                self.stop_server()
                self.django_process.waitForFinished(5000)
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    manager = ServerManager()
    manager.show()
    sys.exit(app.exec_())
