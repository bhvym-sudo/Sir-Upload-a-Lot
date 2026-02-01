from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
                             QScrollArea, QFrame, QMessageBox)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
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

class AccountCard(QFrame):
    def __init__(self, account, parent_window):
        super().__init__()
        self.account = account
        self.parent_window = parent_window
        self.init_ui()
    
    def init_ui(self):
        self.setObjectName("accountCard")
        self.setFixedHeight(100)
        
        layout = QHBoxLayout()
        layout.setContentsMargins(25, 20, 25, 20)
        layout.setSpacing(20)
        
        info_layout = QVBoxLayout()
        info_layout.setSpacing(8)
        
        email_label = QLabel(self.account['email'])
        email_label.setFont(QFont("Arial", 13, QFont.Bold))
        email_label.setObjectName("accountEmail")
        info_layout.addWidget(email_label)
        
        if self.account.get('student_id'):
            id_label = QLabel(f"ID: {self.account['student_id']}")
            id_label.setFont(QFont("Arial", 10))
            id_label.setObjectName("accountId")
            info_layout.addWidget(id_label)
        
        layout.addLayout(info_layout, stretch=1)
        
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        login_btn = QPushButton("Login")
        login_btn.setObjectName("accountActionButton")
        login_btn.setCursor(Qt.PointingHandCursor)
        login_btn.setFixedSize(90, 40)
        login_btn.clicked.connect(self.login)
        button_layout.addWidget(login_btn)
        
        remove_btn = QPushButton("Remove")
        remove_btn.setObjectName("accountRemoveButton")
        remove_btn.setCursor(Qt.PointingHandCursor)
        remove_btn.setFixedSize(90, 40)
        remove_btn.clicked.connect(self.remove)
        button_layout.addWidget(remove_btn)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def login(self):
        self.parent_window.login_with_account(self.account)
    
    def remove(self):
        reply = QMessageBox.question(
            self,
            "Remove Account",
            f"Are you sure you want to remove {self.account['email']}?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.parent_window.remove_account(self.account['email'])

class AccountSwitcher(QWidget):
    def __init__(self):
        super().__init__()
        self.creds_manager = CredentialsManager()
        self.dashboard = None
        self.init_ui()
        self.load_accounts()
    
    def init_ui(self):
        self.setWindowTitle("Sir Upload-a-Lot - Account Switcher")
        self.setFixedSize(1200, 700)
        
        self.setStyleSheet("""
            QWidget {
                background-color: #1e1e1e;
                color: #e0e0e0;
            }
            QLabel {
                color: #e0e0e0;
                background-color: transparent;
            }
            QFrame#accountCard {
                background-color: #2a2a2a;
                border: 1px solid #3a3a3a;
                border-radius: 12px;
            }
            QFrame#accountCard:hover {
                background-color: #353535;
                border: 1px solid #3498db;
            }
            QLabel#accountEmail {
                color: #ffffff;
            }
            QLabel#accountId {
                color: #999999;
            }
            QPushButton#accountActionButton {
                background-color: #3498db;
                color: white;
                border-radius: 8px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton#accountActionButton:hover {
                background-color: #2980b9;
            }
            QPushButton#accountRemoveButton {
                background-color: #e74c3c;
                color: white;
                border-radius: 8px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton#accountRemoveButton:hover {
                background-color: #c0392b;
            }
            QPushButton#addAccountButton {
                background-color: #2ecc71;
                color: white;
                padding: 15px 30px;
                border-radius: 10px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton#addAccountButton:hover {
                background-color: #27ae60;
            }
            QScrollArea {
                border: none;
                background-color: transparent;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(60, 60, 60, 60)
        layout.setSpacing(30)
        
        title = QLabel("Select Account")
        title.setFont(QFont("Arial", 32, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        subtitle = QLabel("Choose an account to continue")
        subtitle.setFont(QFont("Arial", 13))
        subtitle.setStyleSheet("color: #999999;")
        subtitle.setAlignment(Qt.AlignCenter)
        layout.addWidget(subtitle)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        self.accounts_container = QWidget()
        self.accounts_layout = QVBoxLayout()
        self.accounts_layout.setSpacing(15)
        self.accounts_layout.setContentsMargins(0, 0, 0, 0)
        self.accounts_container.setLayout(self.accounts_layout)
        
        scroll.setWidget(self.accounts_container)
        layout.addWidget(scroll)
        
        add_btn = QPushButton("+ Add New Account")
        add_btn.setObjectName("addAccountButton")
        add_btn.setCursor(Qt.PointingHandCursor)
        add_btn.setFixedHeight(50)
        add_btn.clicked.connect(self.add_new_account)
        layout.addWidget(add_btn)
        
        self.setLayout(layout)
    
    def load_accounts(self):
        while self.accounts_layout.count():
            child = self.accounts_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        accounts = self.creds_manager.get_accounts()
        
        if not accounts:
            no_accounts = QLabel("No accounts found.\nClick 'Add New Account' to get started!")
            no_accounts.setAlignment(Qt.AlignCenter)
            no_accounts.setStyleSheet("color: #7f8c8d; font-size: 16px; padding: 40px;")
            self.accounts_layout.addWidget(no_accounts)
        else:
            for account in accounts:
                card = AccountCard(account, self)
                self.accounts_layout.addWidget(card)
        
        self.accounts_layout.addStretch()
    
    def login_with_account(self, account):
        self.worker = LoginWorker(account['email'], account['password'])
        self.worker.finished.connect(lambda data: self.on_login_success(data, account))
        self.worker.error.connect(self.on_login_error)
        self.worker.start()
    
    def on_login_success(self, auth_data, account):
        if not auth_data or not auth_data.get('session_id'):
            QMessageBox.critical(self, "Login Failed", "Invalid response from server.")
            return
        
        student_id = auth_data.get('student_id')
        self.creds_manager.add_account(account['email'], account['password'], student_id)
        
        from gui.dashboard import Dashboard
        self.dashboard = Dashboard(auth_data)
        self.dashboard.account_switcher = self
        self.dashboard.show()
        self.hide()
    
    def on_login_error(self, error_message):
        QMessageBox.critical(self, "Login Error", error_message)
    
    def add_new_account(self):
        from gui.login_window import LoginWindow
        self.login_window = LoginWindow()
        self.login_window.account_switcher = self
        self.login_window.show()
        self.hide()
    
    def remove_account(self, email):
        self.creds_manager.remove_account(email)
        self.load_accounts()
