import requests
import os
import time

# Create a dummy file for testing
with open("test.docx", "w") as f:
    f.write("Dummy content")

url = "http://127.0.0.1:5000/convert"
files = {'file': open('test.docx', 'rb')}

print("Test 1: First request (Should succeed)")
try:
    response = requests.post(url, files={'file': open('test.docx', 'rb')})
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")

print("\nTest 2: Second request (Should fail with 403)")
try:
    response = requests.post(url, files={'file': open('test.docx', 'rb')})
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")

# Cleanup
os.remove("test.docx")
