
import requests

url = "http://127.0.0.1:5000/summarize"

payload = {
    "user_id": 2,
    "document_id": 2
}

print("Testing StudyMate AI PDF Summarization API...\n")

try:
    response = requests.post(url, json=payload)

    print("Status Code:", response.status_code)

    data = response.json()

    if response.status_code == 200:
        print("\nFILE NAME:")
        print(data["file_name"])

        print("\nPAGES PROCESSED:")
        print(data["pages_processed"])

        print("\nSUMMARY:")
        print(data["summary"])

        print("\nKEY POINTS:")

        for index, point in enumerate(data["key_points"], start=1):
            print(f"{index}. {point}")

        print("\nSummarization API Test Successful!")

    else:
        print("\nAPI ERROR:")
        print(data)

except requests.exceptions.ConnectionError:
    print("Cannot connect to Flask. Make sure the server is running.")
