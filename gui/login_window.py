from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QMessageBox, QGraphicsOpacityEffect)
from PyQt5.QtCore import Qt, QPropertyAnimation, QEasingCurve, QThread, pyqtSignal
from PyQt5.QtGui import QFont
import asyncio
from api.auth import get_sid
from api.credentials import CredentialsManager

class LoginWorker(QThread):
    finished = pyqtSignal(object)
    error = pyqtSignal(str)
    
    def __init__(self, email, password):
        super().__init__()
        self.email = email
        self.password = password
    
    def run(self):
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result = loop.run_until_complete(get_sid(self.email, self.password))
            loop.close()
            
            if result:
                self.finished.emit(result)
            else:
                self.error.emit("Login failed. Please check your credentials.")
        except Exception as e:
            self.error.emit(f"Error: {str(e)}")

class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.creds_manager = CredentialsManager()
        self.account_switcher = None
        self.init_ui()
        self.dashboard = None
        
    def init_ui(self):
        self.setWindowTitle("Sir Upload-a-Lot - Login")
        self.setFixedSize(1200, 700)
        
        container = QWidget(self)
        container.setGeometry(0, 0, 1200, 700)
        container.setStyleSheet("""
            QWidget {
                background-color: #ffffff;
            }
        """)
        
        self.setStyleSheet("""
            QWidget {
                background-color: #ffffff;
            }
            QLabel {
                color: #2c3e50;
                background-color: transparent;
            }
            QLineEdit {
                padding: 14px;
                border: 2px solid #e0e0e0;
                border-radius: 10px;
                background-color: #f8f9fa;
                font-size: 14px;
                color: #2c3e50;
            }
            QLineEdit:focus {
                border: 2px solid #3498db;
                background-color: white;
            }
            QPushButton {
                padding: 14px;
                border: none;
                border-radius: 10px;
                background-color: #3498db;
                color: white;
                font-size: 15px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #21618c;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)
        
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        spacer_left = QWidget()
        spacer_left.setFixedWidth(350)
        main_layout.addWidget(spacer_left)
        
        form_container = QWidget()
        form_container.setMaximumWidth(500)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(50, 80, 50, 80)
        layout.setSpacing(20)
        
        title = QLabel("Sir Upload-a-Lot")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Arial", 32, QFont.Bold))
        title.setStyleSheet("color: #2c3e50; margin-bottom: 10px; background-color: transparent;")
        layout.addWidget(title)
        
        subtitle = QLabel("Secure Document Management")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setFont(QFont("Arial", 13))
        subtitle.setStyleSheet("color: #7f8c8d; margin-bottom: 40px; background-color: transparent;")
        layout.addWidget(subtitle)
        
        email_label = QLabel("Email Address")
        email_label.setFont(QFont("Arial", 12, QFont.Bold))
        email_label.setStyleSheet("color: #2c3e50; background-color: transparent; margin-top: 10px;")
        layout.addWidget(email_label)
        
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("student@example.com")
        self.email_input.setMinimumHeight(45)
        layout.addWidget(self.email_input)
        
        password_label = QLabel("Password")
        password_label.setFont(QFont("Arial", 12, QFont.Bold))
        password_label.setStyleSheet("color: #2c3e50; background-color: transparent; margin-top: 15px;")
        layout.addWidget(password_label)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter your password")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setMinimumHeight(45)
        layout.addWidget(self.password_input)
        
        self.login_button = QPushButton("Login")
        self.login_button.setCursor(Qt.PointingHandCursor)
        self.login_button.setMinimumHeight(50)
        self.login_button.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                font-size: 16px;
                font-weight: bold;
                border-radius: 10px;
                margin-top: 20px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #21618c;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)
        self.login_button.clicked.connect(self.handle_login)
        layout.addWidget(self.login_button)
        
        layout.addStretch()
        
        form_container.setLayout(layout)
        main_layout.addWidget(form_container)
        
        spacer_right = QWidget()
        main_layout.addWidget(spacer_right)
        
        self.setLayout(main_layout)
    
    def handle_login(self):
        email = self.email_input.text().strip()
        password = self.password_input.text().strip()
        
        if not email or not password:
            QMessageBox.warning(self, "Input Error", "Please enter both email and password.")
            return
        
        self.login_button.setEnabled(False)
        self.login_button.setText("Logging in...")
        
        self.worker = LoginWorker(email, password)
        self.worker.finished.connect(self.on_login_success)
        self.worker.error.connect(self.on_login_error)
        self.worker.start()
    
    def on_login_success(self, auth_data):
        self.login_button.setEnabled(True)
        self.login_button.setText("Login")
        
        if not auth_data or not auth_data.get('session_id'):
            QMessageBox.critical(self, "Login Failed", "Invalid response from server.")
            return
        
        email = self.email_input.text().strip()
        password = self.password_input.text().strip()
        student_id = auth_data.get('student_id')
        
        self.creds_manager.add_account(email, password, student_id)
        
        from gui.dashboard import Dashboard
        self.dashboard = Dashboard(auth_data)
        self.dashboard.account_switcher = self.account_switcher
        self.dashboard.show()
        self.close()
    
    def on_login_error(self, error_message):
        self.login_button.setEnabled(True)
        self.login_button.setText("Login")
        QMessageBox.critical(self, "Login Error", error_message)
