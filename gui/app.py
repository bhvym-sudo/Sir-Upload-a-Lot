import sys
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt
from gui.account_switcher import AccountSwitcher
from api.credentials import CredentialsManager
from api.auth import get_sid
import asyncio

def main():
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    creds_manager = CredentialsManager()
    active_account = creds_manager.get_active_account()
    
    if active_account:
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            auth_data = loop.run_until_complete(
                get_sid(active_account['email'], active_account['password'])
            )
            loop.close()
            
            if auth_data and auth_data.get('session_id'):
                student_id = auth_data.get('student_id')
                creds_manager.add_account(
                    active_account['email'], 
                    active_account['password'], 
                    student_id
                )
                
                from gui.dashboard import Dashboard
                window = Dashboard(auth_data)
                switcher = AccountSwitcher()
                window.account_switcher = switcher
                window.show()
            else:
                window = AccountSwitcher()
                window.show()
        except:
            window = AccountSwitcher()
            window.show()
    else:
        window = AccountSwitcher()
        window.show()
    
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
