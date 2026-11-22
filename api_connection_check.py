import requests

API_URL = "http://127.0.0.1:8000"

response = requests.get(
    f"{API_URL}/applications/APP-001/findings"
)

print("Status Code:", response.status_code)

data = response.json()

print("\nApplication ID:", data["application_id"])

print("\nFindings:")

for finding in data["findings"]:
    print(
        finding["finding_type"],
        "->",
        finding["review_status"],
    )