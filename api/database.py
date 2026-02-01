import sqlite3
import json
from datetime import datetime
from pathlib import Path

class Database:
    def __init__(self, db_path="camucloud.db"):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS files (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id TEXT,
                    name TEXT,
                    fileID TEXT UNIQUE,
                    fileKey TEXT,
                    fileGetURL TEXT,
                    ext TEXT,
                    size INTEGER,
                    upload_time TEXT,
                    metadata TEXT
                )
            ''')
            
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Database initialization error: {e}")
    
    def add_file(self, student_id, file_data):
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            upload_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            cursor.execute('''
                INSERT INTO files (student_id, name, fileID, fileKey, fileGetURL, ext, size, upload_time, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                student_id,
                file_data.get("name"),
                file_data.get("fileID"),
                file_data.get("fileKey"),
                file_data.get("fileGetURL"),
                file_data.get("ext"),
                file_data.get("size"),
                upload_time,
                json.dumps(file_data)
            ))
            
            conn.commit()
            file_id = cursor.lastrowid
            conn.close()
            return file_id, None
        except sqlite3.IntegrityError:
            return None, "File already exists"
        except Exception as e:
            return None, str(e)
    
    def get_files(self, student_id):
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, name, fileID, fileKey, fileGetURL, ext, size, upload_time, metadata
                FROM files
                WHERE student_id = ?
                ORDER BY upload_time DESC
            ''', (student_id,))
            
            files = []
            for row in cursor.fetchall():
                files.append({
                    "id": row[0],
                    "name": row[1],
                    "fileID": row[2],
                    "fileKey": row[3],
                    "fileGetURL": row[4],
                    "ext": row[5],
                    "size": row[6],
                    "upload_time": row[7],
                    "metadata": json.loads(row[8]) if row[8] else {}
                })
            
            conn.close()
            return files, None
        except Exception as e:
            return None, str(e)
    
    def delete_file(self, file_id, student_id):
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                DELETE FROM files
                WHERE id = ? AND student_id = ?
            ''', (file_id, student_id))
            
            conn.commit()
            deleted = cursor.rowcount > 0
            conn.close()
            return deleted, None
        except Exception as e:
            return False, str(e)
