
from quiz_generator import generate_quiz


sample_text = """
Cybercrime is a criminal activity that involves computers
and networks. Cybercrime includes identity theft, online
fraud, and unauthorized access to computer systems.

Cyber security protects computers, networks, and data
from digital attacks. Information technology plays an
important role in modern communication and business.

The Information Technology Act provides legal recognition
for electronic records and digital signatures in India.
Personal information should be protected from unauthorized
access and misuse.
"""

print("Testing StudyMate AI Quiz Generator...\n")

questions = generate_quiz(
    sample_text,
    number_of_questions=5
)

if not questions:
    print("No questions could be generated.")
else:
    for index, question in enumerate(questions, start=1):
        print(f"\nQUESTION {index}:")
        print(question["question"])

        for option in question["options"]:
            print(f'{option["id"]}. {option["text"]}')

        print("Correct Answer:", question["correct_answer"])
        print("Explanation:", question["explanation"])

    print("\nQuiz Generator Test Completed!")
    print("Questions Generated:", len(questions))
