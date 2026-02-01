from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
                             QScrollArea, QFileDialog, QMessageBox, QFrame, QStackedWidget)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QUrl, QSize
from PyQt5.QtGui import QFont, QDesktopServices, QIcon
import asyncio
import os
from api.upload import UploadAPI
from api.database import Database

class UploadWorker(QThread):
    finished = pyqtSignal(object)
    error = pyqtSignal(str)
    
    def __init__(self, uploader, file_path):
        super().__init__()
        self.uploader = uploader
        self.file_path = file_path
    
    def run(self):
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result, error = loop.run_until_complete(self.uploader.upload_file(self.file_path))
            loop.close()
            
            if error:
                self.error.emit(error)
            else:
                self.finished.emit(result)
        except Exception as e:
            self.error.emit(str(e))

class DownloadWorker(QThread):
    finished = pyqtSignal()
    error = pyqtSignal(str)
    
    def __init__(self, url, save_path):
        super().__init__()
        self.url = url
        self.save_path = save_path
    
    def run(self):
        try:
            import httpx
            with httpx.Client(timeout=60.0) as client:
                response = client.get(self.url)
                if response.status_code == 200:
                    with open(self.save_path, 'wb') as f:
                        f.write(response.content)
                    self.finished.emit()
                else:
                    self.error.emit(f"Download failed: {response.status_code}")
        except Exception as e:
            self.error.emit(str(e))

class FileCard(QFrame):
    def __init__(self, file_data, parent_dashboard):
        super().__init__()
        self.file_data = file_data
        self.parent_dashboard = parent_dashboard
        self.init_ui()
    
    def init_ui(self):
        self.setObjectName("fileCard")
        self.setFrameShape(QFrame.StyledPanel)
        self.setMinimumHeight(70)
        self.setMaximumHeight(70)
        
        layout = QHBoxLayout()
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(15)
        
        icon_label = QLabel("📄")
        icon_label.setFont(QFont("Arial", 24))
        icon_label.setFixedWidth(40)
        layout.addWidget(icon_label)
        
        info_layout = QVBoxLayout()
        info_layout.setSpacing(5)
        
        name_label = QLabel(self.file_data['name'])
        name_label.setFont(QFont("Arial", 12, QFont.Bold))
        name_label.setObjectName("fileName")
        info_layout.addWidget(name_label)
        
        size_mb = self.file_data['size'] / (1024 * 1024)
        details = f"{self.file_data['ext'].upper()} • {size_mb:.2f} MB"
        if self.file_data.get('upload_time'):
            details += f" • {self.file_data['upload_time']}"
        
        details_label = QLabel(details)
        details_label.setFont(QFont("Arial", 9))
        details_label.setObjectName("fileDetails")
        info_layout.addWidget(details_label)
        
        layout.addLayout(info_layout, stretch=1)
        
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        view_button = QPushButton("View")
        view_button.setObjectName("actionButton")
        view_button.setCursor(Qt.PointingHandCursor)
        view_button.setFixedSize(80, 35)
        view_button.clicked.connect(self.view_file)
        button_layout.addWidget(view_button)
        
        download_button = QPushButton("Download")
        download_button.setObjectName("actionButton")
        download_button.setCursor(Qt.PointingHandCursor)
        download_button.setFixedSize(90, 35)
        download_button.clicked.connect(self.download_file)
        button_layout.addWidget(download_button)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def view_file(self):
        url = self.file_data.get('fileGetURL')
        if url:
            QDesktopServices.openUrl(QUrl(url))
        else:
            QMessageBox.warning(self, "Error", "File URL not available")
    
    def download_file(self):
        url = self.file_data.get('fileGetURL')
        if not url:
            QMessageBox.warning(self, "Error", "File URL not available")
            return
        
        default_name = self.file_data['name']
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save File",
            default_name,
            f"All Files (*.*)"
        )
        
        if file_path:
            self.download_worker = DownloadWorker(url, file_path)
            self.download_worker.finished.connect(lambda: self.on_download_success(file_path))
            self.download_worker.error.connect(self.on_download_error)
            self.download_worker.start()
            
            QMessageBox.information(self, "Download", "Download started...")
    
    def on_download_success(self, file_path):
        QMessageBox.information(self, "Success", f"File saved to:\n{file_path}")
    
    def on_download_error(self, error):
        QMessageBox.critical(self, "Download Error", error)

class Dashboard(QWidget):
    def __init__(self, auth_data):
        super().__init__()
        self.auth_data = auth_data
        self.session_id = auth_data['session_id']
        self.student_id = auth_data.get('student_id')
        self.uploader = UploadAPI(self.session_id, self.student_id)
        self.db = Database()
        self.account_switcher = None
        self.init_ui()
        self.switch_to_home()
    
    def init_ui(self):
        self.setWindowTitle("Sir Upload-a-Lot")
        self.setFixedSize(1200, 700)
        self.apply_dark_theme()
        
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        sidebar = self.create_sidebar()
        main_layout.addWidget(sidebar)
        
        self.content_stack = QStackedWidget()
        self.content_stack.setObjectName("contentStack")
        
        self.home_page = self.create_home_page()
        self.files_page = self.create_files_page()
        
        self.content_stack.addWidget(self.home_page)
        self.content_stack.addWidget(self.files_page)
        
        main_layout.addWidget(self.content_stack, stretch=1)
        
        self.setLayout(main_layout)
    
    def apply_dark_theme(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #1e1e1e;
                color: #e0e0e0;
            }
            QLabel {
                color: #e0e0e0;
                background-color: transparent;
            }
            QFrame#sidebar {
                background-color: #252525;
                border: none;
            }
            QPushButton#navButton {
                background-color: transparent;
                border: none;
                color: #e0e0e0;
                padding: 20px;
                text-align: center;
                font-size: 11px;
                border-radius: 8px;
            }
            QPushButton#navButton:hover {
                background-color: #3a3a3a;
            }
            QPushButton#navButton[active="true"] {
                background-color: #3498db;
                color: white;
            }
            QFrame#rightSidebar {
                background-color: #252525;
                border-left: 1px solid #3a3a3a;
            }
            QFrame#fileCard {
                background-color: #2a2a2a;
                border: 1px solid #3a3a3a;
                border-radius: 10px;
            }
            QFrame#fileCard:hover {
                background-color: #353535;
                border: 1px solid #3498db;
            }
            QLabel#fileName {
                color: #ffffff;
            }
            QLabel#fileDetails {
                color: #999999;
            }
            QLabel#pageTitle {
                color: #ffffff;
            }
            QLabel#sectionTitle {
                color: #e0e0e0;
            }
            QLabel#sectionDesc {
                color: #999999;
            }
            QLabel#statsLabel {
                color: #b0b0b0;
            }
            QLabel#featureTitle {
                color: #3498db;
            }
            QLabel#featureDesc {
                color: #b0b0b0;
            }
            QPushButton#uploadButton {
                background-color: #3498db;
                color: white;
                padding: 15px 30px;
                border-radius: 10px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton#uploadButton:hover {
                background-color: #2980b9;
            }
            QPushButton#actionButton {
                background-color: #3498db;
                color: white;
                border-radius: 6px;
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton#actionButton:hover {
                background-color: #2980b9;
            }
            QFrame#divider {
                background-color: #3a3a3a;
                max-height: 1px;
            }
            QScrollArea#fileScroll {
                border: none;
                background-color: transparent;
            }
            QFrame#featureCard {
                background-color: #252525;
                border: 1px solid #3a3a3a;
                border-radius: 12px;
                padding: 20px;
            }
        """)
    
    def create_sidebar(self):
        sidebar = QFrame()
        sidebar.setFixedWidth(90)
        sidebar.setObjectName("sidebar")
        
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 20, 0, 20)
        layout.setSpacing(10)
        
        self.home_btn = QPushButton("🏠\nHome")
        self.home_btn.setCursor(Qt.PointingHandCursor)
        self.home_btn.clicked.connect(self.switch_to_home)
        self.home_btn.setProperty("active", "true")
        self.home_btn.setObjectName("navButton")
        layout.addWidget(self.home_btn)
        
        self.files_btn = QPushButton("📁\nFiles")
        self.files_btn.setCursor(Qt.PointingHandCursor)
        self.files_btn.clicked.connect(self.switch_to_files)
        self.files_btn.setProperty("active", "false")
        self.files_btn.setObjectName("navButton")
        layout.addWidget(self.files_btn)
        
        layout.addStretch()
        
        logout_btn = QPushButton("🚪\nLogout")
        logout_btn.setCursor(Qt.PointingHandCursor)
        logout_btn.clicked.connect(self.logout)
        logout_btn.setObjectName("navButton")
        logout_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        layout.addWidget(logout_btn)
        
        sidebar.setLayout(layout)
        return sidebar
    
    def create_files_page(self):
        page = QWidget()
        page.setObjectName("mainPage")
        
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        center_area = QWidget()
        center_area.setObjectName("centerArea")
        center_layout = QVBoxLayout()
        center_layout.setContentsMargins(40, 40, 40, 40)
        center_layout.setSpacing(20)
        
        title = QLabel("My Documents")
        title.setFont(QFont("Arial", 26, QFont.Bold))
        title.setObjectName("pageTitle")
        center_layout.addWidget(title)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setObjectName("fileScroll")
        
        self.files_container = QWidget()
        self.files_container.setObjectName("filesContainer")
        self.files_layout = QVBoxLayout()
        self.files_layout.setSpacing(10)
        self.files_layout.setContentsMargins(0, 0, 0, 0)
        self.files_container.setLayout(self.files_layout)
        
        scroll.setWidget(self.files_container)
        center_layout.addWidget(scroll)
        
        center_area.setLayout(center_layout)
        main_layout.addWidget(center_area, stretch=1)
        
        right_sidebar = QFrame()
        right_sidebar.setFixedWidth(400)
        right_sidebar.setObjectName("rightSidebar")
        
        right_layout = QVBoxLayout()
        right_layout.setContentsMargins(30, 40, 30, 40)
        right_layout.setSpacing(20)
        
        upload_title = QLabel("Upload Files")
        upload_title.setFont(QFont("Arial", 18, QFont.Bold))
        upload_title.setObjectName("sectionTitle")
        right_layout.addWidget(upload_title)
        
        upload_desc = QLabel("Select files to upload to your account")
        upload_desc.setWordWrap(True)
        upload_desc.setFont(QFont("Arial", 11))
        upload_desc.setObjectName("sectionDesc")
        right_layout.addWidget(upload_desc)
        
        self.upload_button = QPushButton("+ Choose File")
        self.upload_button.setObjectName("uploadButton")
        self.upload_button.setCursor(Qt.PointingHandCursor)
        self.upload_button.clicked.connect(self.upload_file)
        right_layout.addWidget(self.upload_button)
        
        divider = QFrame()
        divider.setFrameShape(QFrame.HLine)
        divider.setObjectName("divider")
        right_layout.addWidget(divider)
        
        stats_label = QLabel("Upload Statistics")
        stats_label.setFont(QFont("Arial", 14, QFont.Bold))
        stats_label.setObjectName("sectionTitle")
        right_layout.addWidget(stats_label)
        
        self.total_files_label = QLabel("Total Files: 0")
        self.total_files_label.setFont(QFont("Arial", 11))
        self.total_files_label.setObjectName("statsLabel")
        right_layout.addWidget(self.total_files_label)
        
        self.total_size_label = QLabel("Total Size: 0 MB")
        self.total_size_label.setFont(QFont("Arial", 11))
        self.total_size_label.setObjectName("statsLabel")
        right_layout.addWidget(self.total_size_label)
        
        right_layout.addStretch()
        
        right_sidebar.setLayout(right_layout)
        main_layout.addWidget(right_sidebar)
        
        page.setLayout(main_layout)
        return page
    
    def create_home_page(self):
        page = QWidget()
        page.setObjectName("homePage")
        
        layout = QVBoxLayout()
        layout.setContentsMargins(60, 60, 60, 60)
        layout.setSpacing(30)
        
        title = QLabel("Welcome to Sir Upload-a-Lot")
        title.setFont(QFont("Arial", 32, QFont.Bold))
        title.setObjectName("pageTitle")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        subtitle = QLabel("Secure Cloud Document Management System")
        subtitle.setFont(QFont("Arial", 14))
        subtitle.setObjectName("sectionDesc")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("margin-bottom: 30px;")
        layout.addWidget(subtitle)
        
        features_container = QWidget()
        features_layout = QVBoxLayout()
        features_layout.setSpacing(20)
        
        features = [
            ("📤 Upload Files", "Securely upload your documents to the cloud with just a few clicks. All files are encrypted and stored safely."),
            ("📂 Manage Documents", "View, organize, and manage all your uploaded files in one centralized location. Easy search and filtering."),
            ("⬇️ Download Anytime", "Access and download your files from anywhere, anytime. Your documents are always available when you need them."),
            ("🔒 Secure Storage", "Your files are protected with enterprise-grade security. End-to-end encryption ensures your data privacy."),
            ("📊 Track Usage", "Monitor your storage usage and upload statistics. Keep track of all your documents with detailed metadata.")
        ]
        
        for emoji_title, description in features:
            feature_card = QFrame()
            feature_card.setObjectName("featureCard")
            
            card_layout = QVBoxLayout()
            card_layout.setSpacing(10)
            
            feature_title = QLabel(emoji_title)
            feature_title.setFont(QFont("Arial", 16, QFont.Bold))
            feature_title.setObjectName("featureTitle")
            card_layout.addWidget(feature_title)
            
            feature_desc = QLabel(description)
            feature_desc.setFont(QFont("Arial", 11))
            feature_desc.setObjectName("featureDesc")
            feature_desc.setWordWrap(True)
            card_layout.addWidget(feature_desc)
            
            feature_card.setLayout(card_layout)
            features_layout.addWidget(feature_card)
        
        features_container.setLayout(features_layout)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setObjectName("fileScroll")
        scroll.setWidget(features_container)
        
        layout.addWidget(scroll)
        
        page.setLayout(layout)
        return page
    
    def switch_to_home(self):
        self.content_stack.setCurrentIndex(0)
        self.home_btn.setProperty("active", "true")
        self.files_btn.setProperty("active", "false")
        self.home_btn.style().unpolish(self.home_btn)
        self.home_btn.style().polish(self.home_btn)
        self.files_btn.style().unpolish(self.files_btn)
        self.files_btn.style().polish(self.files_btn)
    
    def switch_to_files(self):
        self.content_stack.setCurrentIndex(1)
        self.home_btn.setProperty("active", "false")
        self.files_btn.setProperty("active", "true")
        self.home_btn.style().unpolish(self.home_btn)
        self.home_btn.style().polish(self.home_btn)
        self.files_btn.style().unpolish(self.files_btn)
        self.files_btn.style().polish(self.files_btn)
        self.load_files()
    
    def load_files(self):
        while self.files_layout.count():
            child = self.files_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        if not self.student_id:
            no_files_label = QLabel("Unable to load files: Student ID not available")
            no_files_label.setAlignment(Qt.AlignCenter)
            no_files_label.setStyleSheet("color: #e74c3c; font-size: 14px; padding: 40px;")
            self.files_layout.addWidget(no_files_label)
            self.update_stats([], 0)
            return
        
        files, error = self.db.get_files(self.student_id)
        
        if error:
            error_label = QLabel(f"Error loading files: {error}")
            error_label.setAlignment(Qt.AlignCenter)
            error_label.setStyleSheet("color: #e74c3c; font-size: 14px; padding: 40px;")
            self.files_layout.addWidget(error_label)
            self.update_stats([], 0)
            return
        
        if not files:
            no_files_label = QLabel("No files uploaded yet.\nUse the right panel to upload files!")
            no_files_label.setAlignment(Qt.AlignCenter)
            no_files_label.setStyleSheet("color: #95a5a6; font-size: 16px; padding: 60px;")
            self.files_layout.addWidget(no_files_label)
            self.update_stats([], 0)
            return
        
        total_size = sum(f.get('size', 0) for f in files)
        
        for file_data in files:
            file_card = FileCard(file_data, self)
            self.files_layout.addWidget(file_card)
        
        self.files_layout.addStretch()
        self.update_stats(files, total_size)
    
    def update_stats(self, files, total_size):
        self.total_files_label.setText(f"Total Files: {len(files)}")
        total_mb = total_size / (1024 * 1024)
        self.total_size_label.setText(f"Total Size: {total_mb:.2f} MB")
    
    def upload_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select File to Upload",
            "",
            "All Files (*.*)"
        )
        
        if not file_path:
            return
        
        if not os.path.exists(file_path):
            QMessageBox.warning(self, "Error", "File does not exist")
            return
        
        self.upload_button.setEnabled(False)
        self.upload_button.setText("Uploading...")
        
        self.upload_worker = UploadWorker(self.uploader, file_path)
        self.upload_worker.finished.connect(self.on_upload_success)
        self.upload_worker.error.connect(self.on_upload_error)
        self.upload_worker.start()
    
    def on_upload_success(self, file_data):
        self.upload_button.setEnabled(True)
        self.upload_button.setText("+ Choose File")
        
        if not self.student_id:
            QMessageBox.warning(self, "Error", "Cannot save file: Student ID not available")
            return
        
        file_id, error = self.db.add_file(self.student_id, file_data)
        
        if error:
            QMessageBox.critical(self, "Database Error", f"File uploaded but not saved locally:\n{error}")
        else:
            QMessageBox.information(self, "Success", "File uploaded successfully!")
            self.load_files()
    
    def on_upload_error(self, error):
        self.upload_button.setEnabled(True)
        self.upload_button.setText("+ Choose File")
        QMessageBox.critical(self, "Upload Error", f"Upload failed:\n{error}")
    
    def logout(self):
        reply = QMessageBox.question(
            self,
            "Logout",
            "Are you sure you want to logout?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            from api.credentials import CredentialsManager
            from gui.account_switcher import AccountSwitcher
            
            creds_manager = CredentialsManager()
            creds_manager.clear_active()
            
            if self.account_switcher:
                self.account_switcher.load_accounts()
                self.account_switcher.show()
            else:
                switcher = AccountSwitcher()
                switcher.show()
            
            self.close()
