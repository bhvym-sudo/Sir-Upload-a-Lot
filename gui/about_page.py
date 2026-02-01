from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

class AboutPage(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()
    
    def init_ui(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #ffffff;
            }
            QLabel {
                color: #2c3e50;
                background-color: transparent;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(20)
        
        title = QLabel("About Sir Upload-a-Lot")
        title.setFont(QFont("Arial", 24, QFont.Bold))
        title.setStyleSheet("color: #2c3e50;")
        layout.addWidget(title)
        
        version = QLabel("Version 1.0.0")
        version.setFont(QFont("Arial", 12))
        version.setStyleSheet("color: #7f8c8d; margin-bottom: 20px;")
        layout.addWidget(version)
        
        description = QLabel(
            "Sir Upload-a-Lot is a secure document management application designed for students "
            "to seamlessly upload, manage, and access their files in the cloud."
        )
        description.setWordWrap(True)
        description.setFont(QFont("Arial", 12))
        description.setStyleSheet("color: #34495e; line-height: 1.6; margin-bottom: 20px;")
        layout.addWidget(description)
        
        features_title = QLabel("Features:")
        features_title.setFont(QFont("Arial", 14, QFont.Bold))
        features_title.setStyleSheet("color: #2c3e50; margin-top: 20px;")
        layout.addWidget(features_title)
        
        features = [
            "• Secure authentication with CAMU system",
            "• Easy file upload with drag-and-drop support",
            "• View all uploaded documents in one place",
            "• Download files to any location",
            "• Quick file preview in browser",
            "• Automatic metadata tracking"
        ]
        
        for feature in features:
            feature_label = QLabel(feature)
            feature_label.setFont(QFont("Arial", 11))
            feature_label.setStyleSheet("color: #555; padding-left: 10px;")
            layout.addWidget(feature_label)
        
        layout.addStretch()
        
        footer = QLabel("© 2026 Sir Upload-a-Lot. All rights reserved.")
        footer.setAlignment(Qt.AlignCenter)
        footer.setFont(QFont("Arial", 9))
        footer.setStyleSheet("color: #95a5a6; margin-top: 30px;")
        layout.addWidget(footer)
        
        self.setLayout(layout)
