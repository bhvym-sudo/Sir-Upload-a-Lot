import httpx
import json

async def get_sid(email, password):
    login_url = "https://student.bennetterp.camu.in/login/validate"
    payload = {
        "dtype": "M",
        "Email": email,
        "pwd": password
    }
    
    print(f"[AUTH] Attempting login for {email}...")
    
    try:
        async with httpx.AsyncClient(follow_redirects=True) as client:
            response = await client.post(login_url, json=payload)
            
            if response.status_code != 200:
                print(f"[AUTH] Error: Server returned status code {response.status_code}")
                return None, None
            
            session_id = response.cookies.get("connect.sid")
            
            if not session_id:
                print("[AUTH] Error: No session ID in response")
                return None, None
            
            data = response.json()
            student_data = data.get("output", {}).get("data", {})
            
            login_details = student_data.get("logindetails", {})
            if not login_details:
                print("[AUTH] Error: Invalid credentials or account not found")
                return None, None
            
            student_array = login_details.get("Student", [])
            if student_array and len(student_array) > 0:
                student_id = student_array[0].get("StuID")
                print(f"[AUTH] Student ID: {student_id}")
            else:
                print("[AUTH] Warning: Could not find Student ID in the response")
                student_id = None
            
            progression_data = student_data.get("progressionData", [])
            if progression_data and len(progression_data) > 0:
                logged_in_id = progression_data[0].get("PrID")
                print(f"[AUTH] Logged In ID (PrID): {logged_in_id}")
            else:
                print("[AUTH] Warning: Could not find PrID in the response")
                logged_in_id = None
            
            print(f"[AUTH] Login successful! Got session ID: {session_id[:10]}...")
            return {
                'session_id': session_id,
                'student_id': student_id,
                'logged_in_id': logged_in_id,
                'student_data': student_data
            }
    except Exception as e:
        print(f"[AUTH] Error during login: {e}")
        return None