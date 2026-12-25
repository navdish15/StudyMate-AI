
import requests

API_URL = "http://127.0.0.1:5000/generate-quiz"

# Existing test student and PDF.
USER_ID = 2
DOCUMENT_ID = 2

payload = {
    "user_id": USER_ID,
    "document_id": DOCUMENT_ID,
    "number_of_questions": 5
}

print("Testing StudyMate AI Quiz Generation API...\n")

try:
    response = requests.post(API_URL, json=payload)

    print("Status Code:", response.status_code)

    data = response.json()

    if response.ok:
        print("\nFILE NAME:")
        print(data["file_name"])

        print("\nPAGES PROCESSED:")
        print(data["pages_processed"])

        print("\nQUESTIONS GENERATED:")
        print(data["questions_generated"])

        for index, question in enumerate(data["questions"], start=1):
            print(f"\nQUESTION {index}:")
            print(question["question"])

            for option in question["options"]:
                print(f'{option["id"]}. {option["text"]}')

            print("Correct Answer:", question["correct_answer"])
            print("Explanation:", question["explanation"])

        print("\nQuiz Generation API Test Successful!")

    else:
        print("\nAPI ERROR:")
        print(data)

except requests.exceptions.ConnectionError:
    print("Could not connect to Flask. Start the backend server first.")
