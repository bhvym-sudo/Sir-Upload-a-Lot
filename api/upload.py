import httpx
import os
from pathlib import Path

class UploadAPI:
    def __init__(self, session_id, student_id):
        self.session_id = session_id
        self.student_id = student_id
        self.base_url = "https://student.bennetterp.camu.in"
        self.headers = {
            "accept": "application/json, text/plain, */*",
            "content-type": "application/json",
            "appversion": "v2",
            "clienttzofst": "330",
            "origin": self.base_url,
            "referer": f"{self.base_url}/v2/service",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36"
        }
        self.cookies = {
            "connect.sid": session_id,
            "X-App-Type": "student"
        }
    
    async def initialize_upload(self, file_path):
        try:
            file_name = os.path.basename(file_path)
            file_size = os.path.getsize(file_path)
            
            payload = {
                "files": [{
                    "name": file_name,
                    "size": file_size
                }],
                "attachmentFor": "CLOUD_ATTACHMENT"
            }
            
            url = f"{self.base_url}/api/centralreportstore/initialize_file_upload"
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    url,
                    json=payload,
                    headers=self.headers,
                    cookies=self.cookies
                )
                
                if response.status_code != 200:
                    return None, f"Server error: {response.status_code}"
                
                data = response.json()
                output = data.get("output", {})
                errors = output.get("errors")
                
                if errors:
                    return None, f"API error: {errors}"
                
                attachments = output.get("data", {}).get("attachments", [])
                if not attachments:
                    return None, "No attachment data received"
                
                return attachments[0], None
                
        except Exception as e:
            return None, str(e)
    
    async def upload_to_s3(self, presigned_url, file_path, tags):
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                with open(file_path, 'rb') as f:
                    file_content = f.read()
                
                headers = {
                    "x-amz-tagging": tags
                }
                
                response = await client.put(
                    presigned_url,
                    content=file_content,
                    headers=headers
                )
                
                if response.status_code not in [200, 204]:
                    return False, f"Upload failed: {response.status_code}"
                
                return True, None
                
        except Exception as e:
            return False, str(e)
    
    async def upload_file(self, file_path):
        try:
            metadata, error = await self.initialize_upload(file_path)
            if error:
                return None, error
            
            presigned_url = metadata.get("presignedPutURL")
            tags = metadata.get("tags")
            
            if not presigned_url:
                return None, "No presigned URL received"
            
            success, error = await self.upload_to_s3(presigned_url, file_path, tags)
            if not success:
                return None, error
            
            return {
                "name": metadata.get("name"),
                "fileID": metadata.get("fileID"),
                "fileKey": metadata.get("fileKey"),
                "fileGetURL": metadata.get("fileGetURL"),
                "ext": metadata.get("ext"),
                "size": metadata.get("size"),
                "upload_time": None
            }, None
            
        except Exception as e:
            return None, str(e)
