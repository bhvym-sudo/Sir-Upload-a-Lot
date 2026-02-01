import json
import os
from pathlib import Path

class CredentialsManager:
    def __init__(self, creds_file="accounts.json"):
        self.creds_file = creds_file
        self.ensure_file()
    
    def ensure_file(self):
        if not os.path.exists(self.creds_file):
            self.save_accounts([])
    
    def get_accounts(self):
        try:
            with open(self.creds_file, 'r') as f:
                return json.load(f)
        except:
            return []
    
    def save_accounts(self, accounts):
        try:
            with open(self.creds_file, 'w') as f:
                json.dump(accounts, f, indent=2)
            return True
        except Exception as e:
            print(f"Error saving accounts: {e}")
            return False
    
    def add_account(self, email, password, student_id=None):
        accounts = self.get_accounts()
        
        for acc in accounts:
            if acc['email'] == email:
                acc['password'] = password
                acc['student_id'] = student_id
                acc['is_active'] = True
                for other in accounts:
                    if other['email'] != email:
                        other['is_active'] = False
                self.save_accounts(accounts)
                return True
        
        for acc in accounts:
            acc['is_active'] = False
        
        accounts.append({
            'email': email,
            'password': password,
            'student_id': student_id,
            'is_active': True
        })
        
        return self.save_accounts(accounts)
    
    def get_active_account(self):
        accounts = self.get_accounts()
        for acc in accounts:
            if acc.get('is_active', False):
                return acc
        return None
    
    def set_active_account(self, email):
        accounts = self.get_accounts()
        for acc in accounts:
            acc['is_active'] = (acc['email'] == email)
        return self.save_accounts(accounts)
    
    def remove_account(self, email):
        accounts = self.get_accounts()
        accounts = [acc for acc in accounts if acc['email'] != email]
        return self.save_accounts(accounts)
    
    def clear_active(self):
        accounts = self.get_accounts()
        for acc in accounts:
            acc['is_active'] = False
        return self.save_accounts(accounts)
