# Sir Upload-a-Lot

A secure desktop application for students to upload and manage documents in the cloud.

## Features

- Secure student login with session management
- Upload files to CAMU cloud storage
- View all uploaded documents in a clean dashboard
- Download files to local storage
- View files in browser
- Minimalistic and user-friendly interface with smooth animations

## Project Structure

```
CamuCloud/
├── api/
│   ├── __init__.py
│   ├── auth.py          # Authentication module
│   ├── upload.py        # File upload API
│   └── database.py      # SQLite database management
├── gui/
│   ├── __init__.py
│   ├── app.py           # Main application entry
│   ├── login_window.py  # Login interface
│   └── dashboard.py     # Dashboard with file management
├── main.py              # Application launcher
├── requirements.txt     # Python dependencies
└── camucloud.db        # SQLite database (created automatically)
```

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python main.py
```

## Usage

1. Launch the application
2. Login with your student credentials
3. Upload files using the right sidebar panel
4. View and download your uploaded files from the center dashboard

## Requirements

- Python 3.7+
- PyQt5
- httpx
