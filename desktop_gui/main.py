import sys
import subprocess
import os
from PyQt5.QtWidgets import QApplication, QWidget, QPushButton, QVBoxLayout, QLabel, QMessageBox, QLineEdit, QFormLayout, QGroupBox, QCheckBox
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
QCheckBox {
    color: #f0f0f0;
}
"""

class ServerManager(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Django Server Manager")
        self.setGeometry(100, 100, 500, 450) # Increased size for new elements

        self.django_process = None
        self.init_ui()
        self.load_server_settings() # Load settings on startup

    def init_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setAlignment(Qt.AlignTop) # Align to top for better layout with more elements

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
        self.launch_web_crm_button.setEnabled(False) # Initially disabled
        server_layout.addWidget(self.launch_web_crm_button)

        self.copy_url_button = QPushButton("Copy Web CRM URL")
        self.copy_url_button.setStyleSheet("padding: 10px; font-size: 14px;")
        self.copy_url_button.clicked.connect(self.copy_web_crm_url)
        self.copy_url_button.setEnabled(False) # Initially disabled
        server_layout.addWidget(self.copy_url_button)

        # Server Settings Group
        settings_form_layout = QFormLayout()
        self.ip_input = QLineEdit("127.0.0.1") # Default IP
        settings_form_layout.addRow("Server IP:", self.ip_input)

        self.port_input = QLineEdit("8000") # Default Port
        settings_form_layout.addRow("Server Port:", self.port_input)

        self.save_settings_button = QPushButton("Save Server Settings")
        self.save_settings_button.clicked.connect(self.save_server_settings)
        settings_form_layout.addRow(self.save_settings_button)

        self.dark_mode_checkbox = QCheckBox("Enable Dark Mode (GUI)")
        self.dark_mode_checkbox.stateChanged.connect(self.toggle_gui_dark_mode)
        settings_form_layout.addRow(self.dark_mode_checkbox)

        server_layout.addLayout(settings_form_layout) # Add settings form to server layout

        server_group.setLayout(server_layout)
        main_layout.addWidget(server_group)

        # Superuser Creation Group
        self.superuser_group = QGroupBox("Create Superuser") # Make it an instance variable
        self.superuser_group.setVisible(False) # Initially hidden
        superuser_form_layout = QFormLayout()

        # Toggle button for Superuser Creation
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
        self.superuser_group.setLayout(superuser_form_layout) # Use instance variable
        main_layout.addWidget(self.superuser_group) # Add instance variable to layout

        self.setLayout(main_layout)

    def start_server(self):
        if self.django_process is None or self.django_process.state() == QProcess.NotRunning:
            self.django_process = QProcess(self)
            
            # Ensure the virtual environment's python and manage.py are used
            python_executable = os.path.join(PROJECT_ROOT, "venv", "bin", "python")
            manage_py_path = os.path.join(PROJECT_ROOT, "manage.py")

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
            if not self.django_process.waitForFinished(3000): # Wait up to 3 seconds for it to terminate
                self.django_process.kill() # Force kill if it doesn't terminate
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
        data = self.django_process.readAllStandardError().data().decode().strip()
        if data:
            print(f"Django STDERR: {data}")
            if "Error" in data or "Traceback" in data:
                self.status_label.setText("Server Status: Error")
                QMessageBox.critical(self, "Server Error", "An error occurred:\n" + data)

    def handle_state_change(self, state):
        if state == QProcess.NotRunning:
            self.status_label.setText("Server Status: Stopped")
            self.start_button.setEnabled(True)
            self.stop_button.setEnabled(False)
            self.launch_web_crm_button.setEnabled(False) # Disable launch button
            self.copy_url_button.setEnabled(False) # Disable copy URL button
        elif state == QProcess.Running:
            self.status_label.setText("Server Status: Running")
            self.start_button.setEnabled(False)
            self.stop_button.setEnabled(True)
            self.launch_web_crm_button.setEnabled(True) # Enable launch button
            self.copy_url_button.setEnabled(True) # Enable copy URL button

    def toggle_gui_dark_mode(self, state):
        if state == Qt.Checked:
            QApplication.instance().setStyleSheet(DARK_MODE_QSS)
        else:
            QApplication.instance().setStyleSheet("") # Clear stylesheet for light mode

    def load_server_settings(self):
        if os.path.exists(SERVER_CONFIG_FILE):
            with open(SERVER_CONFIG_FILE, "r") as f:
                lines = f.readlines()
                if len(lines) >= 3: # Now expecting 3 lines: IP, Port, DarkMode
                    self.ip_input.setText(lines[0].strip())
                    self.port_input.setText(lines[1].strip())
                    dark_mode_state = int(lines[2].strip())
                    self.dark_mode_checkbox.setChecked(dark_mode_state == 1)
                    self.toggle_gui_dark_mode(dark_mode_state) # Apply dark mode on load
        else:
            # Create default config file if it doesn't exist
            self.save_server_settings()

    def save_server_settings(self):
        ip = self.ip_input.text().strip()
        port = self.port_input.text().strip()
        dark_mode_state = 1 if self.dark_mode_checkbox.isChecked() else 0

        if not ip or not port:
            QMessageBox.warning(self, "Input Error", "Server IP and Port cannot be empty.")
            return

        # Check if server is running
        if self.django_process and self.django_process.state() == QProcess.Running:
            QMessageBox.warning(self, "Settings Saved (Restart Required)",
                                "Server IP and Port settings saved. Please restart the Django server for changes to take effect.")
        else:
            QMessageBox.information(self, "Settings Saved", "Server IP and Port settings saved.")

        with open(SERVER_CONFIG_FILE, "w") as f:
            f.write(f"{ip}\n")
            f.write(f"{port}\n")
            f.write(f"{dark_mode_state}\n")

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
        manage_py_path = os.path.join(PROJECT_ROOT, "manage.py")

        if not os.path.exists(python_executable):
            QMessageBox.critical(self, "Error", f"Python executable not found: {python_executable}")
            return
        if not os.path.exists(manage_py_path):
            QMessageBox.critical(self, "Error", f"manage.py not found: {manage_py_path}")
            return

        # Create a temporary script to create superuser
        temp_script_content = f"""
import os
import sys
import django
from django.conf import settings
from django.contrib.auth import get_user_model

# Add the project root to sys.path so Django can find the settings module
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'des_project.settings')
django.setup()

User = get_user_model()

username = "{username}"
email = "{email}"
password = "{password}"

try:
    if User.objects.filter(username=username).exists():
        print("Error: User with username '{0}' already exists.".format(username))
    else:
        user = User.objects.create_superuser(username=username, email=email, password=password)
        user.save()
        print("Superuser '{0}' created successfully.".format(username))
except Exception as e:
    print("Error creating superuser: {0}".format(e))
"""
        temp_script_path = os.path.join(os.getcwd(), "create_superuser_temp.py")
        with open(temp_script_path, "w") as f:
            f.write(temp_script_content)

        result = subprocess.run(
            [python_executable, temp_script_path],
            capture_output=True,
            text=True,
            check=False, # Don't raise exception for non-zero exit codes
            cwd=PROJECT_ROOT # Set the current working directory to the project root
        )

        os.remove(temp_script_path) # Clean up the temporary script

        if "Superuser" in result.stdout and "created successfully" in result.stdout:
            QMessageBox.information(self, "Success", f"Superuser '{username}' created successfully!")
            self.username_input.clear()
            self.email_input.clear()
            self.password_input.clear()
            self.confirm_password_input.clear()
        else:
            error_message = result.stderr if result.stderr else result.stdout
            QMessageBox.critical(self, "Error", f"Failed to create superuser:\n{error_message}")

    def closeEvent(self, event):
        # Ensure the Django server is stopped when the GUI closes
        if self.django_process and self.django_process.state() == QProcess.Running:
            reply = QMessageBox.question(self, 'Quit Application',
                                         "Django server is running. Do you want to stop it before quitting?",
                                         QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            if reply == QMessageBox.Yes:
                self.stop_server()
                self.django_process.waitForFinished(5000) # Give it time to stop
            else:
                # If user chooses not to stop, the server will continue running in the background
                pass
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    manager = ServerManager()
    manager.show()
    sys.exit(app.exec_())
