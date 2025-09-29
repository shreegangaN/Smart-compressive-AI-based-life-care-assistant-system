import requests

url = "http://127.0.0.1:5000/api/symptom/voice"
files = {"file": open(r"C:\Users\DELL\OneDrive\Desktop\smart-life-care\smart-life-care-backend\app\data\audio\sample.wav", "rb")}
res = requests.post(url, files=files, timeout=60)
print(res.status_code, res.text)
