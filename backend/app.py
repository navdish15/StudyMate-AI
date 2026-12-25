
import os
import io
import uuid
import json
from functools import wraps
from datetime import datetime, timedelta, timezone

import jwt
from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from pymysql.err import IntegrityError
from pypdf import PdfReader

from db import get_db_connection
from embeddings import generate_embedding
from vector_store import search_chunks
from answer_generator import generate_answer
from document_pipeline import process_and_index_document
from summary_generator import summarize_text
from quiz_generator import generate_quiz


# =========================================
# CONFIGURATION
# =========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(BASE_DIR)

load_dotenv(os.path.join(PROJECT_ROOT, ".env"))

JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
JWT_EXPIRATION_HOURS = int(
    os.getenv("JWT_EXPIRATION_HOURS", "24")
)

if not JWT_SECRET_KEY:
    raise RuntimeError(
        "JWT_SECRET_KEY is missing. Add it to the project's root .env file."
    )

if JWT_EXPIRATION_HOURS <= 0:
    raise RuntimeError("JWT_EXPIRATION_HOURS must be greater than zero.")

app = Flask(__name__)

CORS(
    app,
    resources={
        r"/*": {
            "origins": [
                "http://localhost:5173",
                "http://127.0.0.1:5173"
            ]
        }
    }
)

UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = {"pdf"}
MAX_FILE_SIZE = 10 * 1024 * 1024

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = MAX_FILE_SIZE
app.config["JWT_SECRET_KEY"] = JWT_SECRET_KEY


# =========================================
# JWT AUTHENTICATION
# =========================================

def create_access_token(user_id):
    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + timedelta(hours=JWT_EXPIRATION_HOURS)
    }

    return jwt.encode(
        payload,
        app.config["JWT_SECRET_KEY"],
        algorithm="HS256"
    )


def token_required(route_function):
    @wraps(route_function)
    def decorated_function(*args, **kwargs):
        authorization = request.headers.get("Authorization", "")

        if not authorization.startswith("Bearer "):
            return jsonify({
                "error": "Authentication required. Please log in again."
            }), 401

        token = authorization.split(" ", 1)[1].strip()

        if not token:
            return jsonify({
                "error": "Authentication token is missing."
            }), 401

        try:
            payload = jwt.decode(
                token,
                app.config["JWT_SECRET_KEY"],
                algorithms=["HS256"]
            )

            user_id = int(payload["sub"])

            if user_id <= 0:
                raise ValueError("Invalid user ID.")

            request.user_id = user_id

        except jwt.ExpiredSignatureError:
            return jsonify({
                "error": "Your session has expired. Please log in again."
            }), 401

        except (jwt.InvalidTokenError, ValueError, TypeError, KeyError):
            return jsonify({
                "error": "Invalid authentication token. Please log in again."
            }), 401

        return route_function(*args, **kwargs)

    return decorated_function


# =========================================
# HELPERS
# =========================================

def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


def validate_pdf(file):
    """
    Validate actual PDF content before saving.

    Rejects:
    - Files that are not genuine PDFs
    - Corrupted PDFs
    - Encrypted PDFs
    - PDFs with no pages
    - PDFs without a valid EOF marker
    """

    try:
        file.stream.seek(0)

        # Check the PDF file signature.
        header = file.stream.read(8)

        if not header.startswith(b"%PDF-"):
            return False

        # Read the complete file.
        file.stream.seek(0)
        pdf_bytes = file.stream.read()

        if not pdf_bytes:
            return False

        # Check for the PDF end-of-file marker.
        if b"%%EOF" not in pdf_bytes[-2048:]:
            return False

        # Validate the PDF structure.
        reader = PdfReader(
            io.BytesIO(pdf_bytes),
            strict=True
        )

        if reader.is_encrypted:
            return False

        if len(reader.pages) == 0:
            return False

        return True

    except Exception:
        return False

    finally:
        file.stream.seek(0)


def parse_sources(sources):
    if not sources:
        return []

    if isinstance(sources, str):
        try:
            sources = json.loads(sources)
        except (json.JSONDecodeError, TypeError):
            return []

    return sources if isinstance(sources, list) else []


def parse_questions(questions):
    if isinstance(questions, str):
        questions = json.loads(questions)

    if isinstance(questions, list):
        return questions

    return []


def get_positive_int(value):
    try:
        number = int(value)
        return number if number > 0 else None
    except (ValueError, TypeError):
        return None


# =========================================
# HOME
# =========================================

@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Welcome to StudyMate AI!",
        "status": "running"
    })


# =========================================
# HEALTH CHECK
# =========================================

@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "message": "StudyMate AI backend is running."
    })


# =========================================
# STUDENT REGISTRATION
# =========================================

@app.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "Invalid request data."}), 400

    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    password = data.get("password", "")

    if not name or not email or not password:
        return jsonify({
            "error": "Name, email and password are required."
        }), 400

    if not isinstance(password, str) or len(password) < 8:
        return jsonify({
            "error": "Password must contain at least 8 characters."
        }), 400

    hashed_password = generate_password_hash(password)
    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO users (name, email, password)
                VALUES (%s, %s, %s)
                """,
                (name, email, hashed_password)
            )

            user_id = cursor.lastrowid

        connection.commit()

        return jsonify({
            "message": "Student registered successfully!",
            "user_id": user_id
        }), 201

    except IntegrityError:
        connection.rollback()
        return jsonify({
            "error": "This email is already registered."
        }), 409

    except Exception:
        connection.rollback()
        app.logger.exception("Registration failed.")
        return jsonify({
            "error": "Registration failed. Please try again."
        }), 500

    finally:
        connection.close()


# =========================================
# STUDENT LOGIN
# =========================================

@app.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "Invalid request data."}), 400

    email = str(data.get("email", "")).strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({
            "error": "Email and password are required."
        }), 400

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, name, email, password
                FROM users
                WHERE email = %s
                """,
                (email,)
            )

            user = cursor.fetchone()

        if not user or not check_password_hash(
            user["password"], password
        ):
            return jsonify({
                "error": "Invalid email or password."
            }), 401

        token = create_access_token(user["id"])

        return jsonify({
            "message": "Successfully logged in.",
            "token": token,
            "user": {
                "id": user["id"],
                "name": user["name"],
                "email": user["email"]
            }
        }), 200

    except Exception:
        app.logger.exception("Login failed.")
        return jsonify({
            "error": "Login failed. Please try again."
        }), 500

    finally:
        connection.close()


# =========================================
# PDF UPLOAD AND AUTOMATIC PROCESSING
# =========================================

@app.route("/upload", methods=["POST"])
@token_required
def upload():
    user_id = request.user_id

    if "file" not in request.files:
        return jsonify({"error": "No file selected."}), 400

    file = request.files["file"]

    if file.filename == "":
        return jsonify({"error": "No file selected."}), 400

    if not allowed_file(file.filename):
        return jsonify({
            "error": "Only PDF files are allowed."
        }), 400

    original_filename = secure_filename(file.filename)

    if not original_filename:
        return jsonify({"error": "Invalid filename."}), 400

    # Reject invalid PDFs before saving or creating database records.
    if not validate_pdf(file):
        return jsonify({
            "error": "Invalid, corrupted, encrypted or empty PDF file."
        }), 400

    unique_filename = f"{uuid.uuid4().hex}_{original_filename}"
    file_path = os.path.join(UPLOAD_FOLDER, unique_filename)

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT id FROM users WHERE id = %s",
                (user_id,)
            )

            user = cursor.fetchone()

            if not user:
                return jsonify({
                    "error": "Student not found."
                }), 404

        # Save only after successful validation.
        file.stream.seek(0)
        file.save(file_path)

        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO documents
                    (user_id, file_name, file_path)
                    VALUES (%s, %s, %s)
                    """,
                    (user_id, original_filename, file_path)
                )

                document_id = cursor.lastrowid

            connection.commit()

        except Exception:
            connection.rollback()

            if os.path.exists(file_path):
                os.remove(file_path)

            raise

    except Exception:
        app.logger.exception("PDF upload failed.")

        if os.path.exists(file_path):
            os.remove(file_path)

        return jsonify({
            "error": "PDF upload failed. Please try again."
        }), 500

    finally:
        connection.close()

    try:
        processing_result = process_and_index_document(
            document_id=document_id,
            pdf_path=file_path
        )

        return jsonify({
            "message": "PDF uploaded and processed successfully!",
            "document_id": document_id,
            "file_name": original_filename,
            "processing_status": processing_result["status"],
            "pages_processed": processing_result["pages_saved"]
        }), 201

    except Exception:
        app.logger.exception(
            "Document processing failed for document %s",
            document_id
        )

        return jsonify({
            "error": "PDF was uploaded, but automatic processing failed.",
            "document_id": document_id,
            "processing_status": "failed"
        }), 500


# =========================================
# GET STUDENT DOCUMENTS
# =========================================

@app.route("/documents/<int:user_id>", methods=["GET"])
@token_required
def get_documents(user_id):
    authenticated_user_id = request.user_id

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, file_name, upload_date
                FROM documents
                WHERE user_id = %s
                ORDER BY upload_date DESC
                """,
                (authenticated_user_id,)
            )

            documents = cursor.fetchall()

        for document in documents:
            if document["upload_date"]:
                document["upload_date"] = (
                    document["upload_date"].isoformat()
                )

        return jsonify(documents), 200

    except Exception:
        app.logger.exception("Loading documents failed.")
        return jsonify({
            "error": "Unable to load your documents."
        }), 500

    finally:
        connection.close()


# =========================================
# PDF NOTES SUMMARIZATION
# =========================================

@app.route("/summarize", methods=["POST"])
@token_required
def summarize():
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "Invalid request data."}), 400

    user_id = request.user_id
    document_id = get_positive_int(data.get("document_id"))

    if not document_id:
        return jsonify({
            "error": "A valid document ID is required."
        }), 400

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, file_name
                FROM documents
                WHERE id = %s AND user_id = %s
                """,
                (document_id, user_id)
            )

            document = cursor.fetchone()

        if not document:
            return jsonify({
                "error": "Document not found or access denied."
            }), 404

        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT page_number, extracted_text
                FROM document_pages
                WHERE document_id = %s
                ORDER BY page_number ASC
                """,
                (document_id,)
            )

            pages = cursor.fetchall()

        if not pages:
            return jsonify({
                "error": "No extracted text found. Please process the PDF first."
            }), 404

        full_text = "\n".join(
            page["extracted_text"] or ""
            for page in pages
        )

        if not full_text.strip():
            return jsonify({
                "error": "This PDF does not contain readable text."
            }), 400

        result = summarize_text(
            text=full_text,
            max_sentences=8
        )

        return jsonify({
            "message": "PDF summary generated successfully!",
            "document_id": document_id,
            "file_name": document["file_name"],
            "pages_processed": len(pages),
            "summary": result["summary"],
            "key_points": result["key_points"]
        }), 200

    except Exception:
        app.logger.exception("PDF summarization failed.")
        return jsonify({
            "error": "Unable to summarize this document."
        }), 500

    finally:
        connection.close()


# =========================================
# PDF QUIZ GENERATION
# =========================================

@app.route("/generate-quiz", methods=["POST"])
@token_required
def create_quiz():
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "Invalid request data."}), 400

    user_id = request.user_id
    document_id = get_positive_int(data.get("document_id"))

    try:
        number_of_questions = int(
            data.get("number_of_questions", 5)
        )
    except (ValueError, TypeError):
        return jsonify({
            "error": "Invalid question count."
        }), 400

    if not document_id:
        return jsonify({
            "error": "A valid document ID is required."
        }), 400

    if not 1 <= number_of_questions <= 20:
        return jsonify({
            "error": "Number of questions must be between 1 and 20."
        }), 400

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, file_name
                FROM documents
                WHERE id = %s AND user_id = %s
                """,
                (document_id, user_id)
            )

            document = cursor.fetchone()

        if not document:
            return jsonify({
                "error": "Document not found or access denied."
            }), 404

        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT page_number, extracted_text
                FROM document_pages
                WHERE document_id = %s
                ORDER BY page_number ASC
                """,
                (document_id,)
            )

            pages = cursor.fetchall()

        if not pages:
            return jsonify({
                "error": "No extracted text found. Please process the PDF first."
            }), 404

        full_text = "\n".join(
            page["extracted_text"] or ""
            for page in pages
        )

        if not full_text.strip():
            return jsonify({
                "error": "This PDF does not contain readable text."
            }), 400

        questions = generate_quiz(
            text=full_text,
            number_of_questions=number_of_questions
        )

        if not questions:
            return jsonify({
                "error": "Not enough suitable content to generate quiz questions."
            }), 422

        private_questions = []

        for index, question in enumerate(questions, start=1):
            private_question = dict(question)
            private_question["id"] = f"q{index}"
            private_questions.append(private_question)

        questions_json = json.dumps(
            private_questions,
            ensure_ascii=False
        )

        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO quiz_sessions
                (user_id, document_id, questions)
                VALUES (%s, %s, %s)
                """,
                (user_id, document_id, questions_json)
            )

            quiz_id = cursor.lastrowid

        connection.commit()

        public_questions = []

        for question in private_questions:
            public_questions.append({
                "id": question["id"],
                "question": question["question"],
                "options": question["options"]
            })

        return jsonify({
            "message": "Quiz generated successfully!",
            "quiz_id": quiz_id,
            "document_id": document_id,
            "file_name": document["file_name"],
            "pages_processed": len(pages),
            "requested_questions": number_of_questions,
            "questions_generated": len(public_questions),
            "questions": public_questions
        }), 200

    except Exception:
        connection.rollback()
        app.logger.exception("Quiz generation failed.")
        return jsonify({
            "error": "Unable to generate a quiz for this document."
        }), 500

    finally:
        connection.close()


# =========================================
# SUBMIT QUIZ AND CHECK ANSWERS
# =========================================

@app.route("/submit-quiz", methods=["POST"])
@token_required
def submit_quiz():
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "Invalid request data."}), 400

    user_id = request.user_id
    document_id = get_positive_int(data.get("document_id"))
    quiz_id = get_positive_int(data.get("quiz_id"))
    answers = data.get("answers")

    if not document_id or not quiz_id or not isinstance(answers, dict):
        return jsonify({
            "error": "Document ID, quiz ID and answers are required."
        }), 400

    connection = get_db_connection()

    try:
        connection.begin()

        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, questions, submitted_at
                FROM quiz_sessions
                WHERE id = %s
                  AND user_id = %s
                  AND document_id = %s
                FOR UPDATE
                """,
                (quiz_id, user_id, document_id)
            )

            quiz_session = cursor.fetchone()

        if not quiz_session:
            connection.rollback()
            return jsonify({
                "error": "Quiz not found or access denied."
            }), 404

        if quiz_session["submitted_at"] is not None:
            connection.rollback()
            return jsonify({
                "error": "This quiz has already been submitted."
            }), 409

        private_questions = parse_questions(
            quiz_session["questions"]
        )

        if not private_questions:
            connection.rollback()
            return jsonify({
                "error": "Quiz questions could not be loaded."
            }), 500

        expected_ids = {
            question["id"] for question in private_questions
        }

        if set(answers.keys()) != expected_ids:
            connection.rollback()
            return jsonify({
                "error": "Please answer every question before submitting."
            }), 400

        results = []
        correct_count = 0

        for question in private_questions:
            question_id = question["id"]

            selected_answer = str(
                answers.get(question_id, "")
            ).strip().upper()

            correct_answer = str(
                question["correct_answer"]
            ).strip().upper()

            valid_options = {
                option["id"]: option["text"]
                for option in question["options"]
            }

            if selected_answer not in valid_options:
                connection.rollback()
                return jsonify({
                    "error": f"Invalid option for {question_id}."
                }), 400

            is_correct = selected_answer == correct_answer

            if is_correct:
                correct_count += 1

            results.append({
                "question_id": question_id,
                "question": question["question"],
                "selected_answer": selected_answer,
                "selected_option_text": valid_options[selected_answer],
                "correct_answer": correct_answer,
                "correct_option_text": valid_options.get(
                    correct_answer, correct_answer
                ),
                "is_correct": is_correct,
                "explanation": question.get("explanation", "")
            })

        total_questions = len(private_questions)
        percentage = round(
            (correct_count / total_questions) * 100, 2
        )

        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO quiz_results
                (
                    user_id,
                    document_id,
                    total_questions,
                    correct_answers,
                    score
                )
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    user_id,
                    document_id,
                    total_questions,
                    correct_count,
                    percentage
                )
            )

            result_id = cursor.lastrowid

            cursor.execute(
                """
                UPDATE quiz_sessions
                SET submitted_at = NOW()
                WHERE id = %s
                """,
                (quiz_id,)
            )

        connection.commit()

        return jsonify({
            "message": "Quiz submitted and evaluated successfully!",
            "result_id": result_id,
            "quiz_id": quiz_id,
            "total_questions": total_questions,
            "correct_answers": correct_count,
            "wrong_answers": total_questions - correct_count,
            "score": percentage,
            "results": results
        }), 200

    except Exception:
        connection.rollback()
        app.logger.exception("Quiz submission failed.")
        return jsonify({
            "error": "Unable to submit this quiz."
        }), 500

    finally:
        connection.close()


# =========================================
# ASK AI AND SAVE CHAT HISTORY WITH SOURCES
# =========================================

@app.route("/ask", methods=["POST"])
@token_required
def ask():
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "Invalid request data."}), 400

    user_id = request.user_id
    document_id = get_positive_int(data.get("document_id"))
    question = str(data.get("question", "")).strip()

    if not document_id or not question:
        return jsonify({
            "error": "Document ID and question are required."
        }), 400

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, file_name
                FROM documents
                WHERE id = %s AND user_id = %s
                """,
                (document_id, user_id)
            )

            document = cursor.fetchone()

        if not document:
            return jsonify({
                "error": "Document not found or access denied."
            }), 404

        query_embedding = generate_embedding(question)

        retrieved_chunks = search_chunks(
            query_embedding=query_embedding,
            document_id=document_id,
            n_results=3
        )

        result = generate_answer(
            question=question,
            retrieved_chunks=retrieved_chunks
        )

        answer = result["answer"]
        sources = result.get("sources", [])

        sources_json = json.dumps(
            sources,
            ensure_ascii=False
        )

        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO chat_history
                (user_id, document_id, question, answer, sources)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    user_id,
                    document_id,
                    question,
                    answer,
                    sources_json
                )
            )

            chat_id = cursor.lastrowid

        connection.commit()

        return jsonify({
            "chat_id": chat_id,
            "question": question,
            "answer": answer,
            "sources": sources,
            "document_id": document_id,
            "file_name": document["file_name"]
        }), 200

    except Exception:
        connection.rollback()
        app.logger.exception("Question answering failed.")
        return jsonify({
            "error": "Unable to answer your question. Please try again."
        }), 500

    finally:
        connection.close()


# =========================================
# GET PREVIOUS CHAT HISTORY WITH SOURCES
# =========================================

@app.route(
    "/chat-history/<int:user_id>/<int:document_id>",
    methods=["GET"]
)
@token_required
def get_chat_history(user_id, document_id):
    authenticated_user_id = request.user_id

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id
                FROM documents
                WHERE id = %s AND user_id = %s
                """,
                (document_id, authenticated_user_id)
            )

            document = cursor.fetchone()

            if not document:
                return jsonify({
                    "error": "Document not found or access denied."
                }), 404

            cursor.execute(
                """
                SELECT id, question, answer, sources, created_at
                FROM chat_history
                WHERE user_id = %s AND document_id = %s
                ORDER BY created_at ASC, id ASC
                """,
                (authenticated_user_id, document_id)
            )

            conversations = cursor.fetchall()

        for conversation in conversations:
            if conversation["created_at"]:
                conversation["created_at"] = (
                    conversation["created_at"].isoformat()
                )

            conversation["sources"] = parse_sources(
                conversation.get("sources")
            )

        return jsonify(conversations), 200

    except Exception:
        app.logger.exception("Loading chat history failed.")
        return jsonify({
            "error": "Unable to load chat history."
        }), 500

    finally:
        connection.close()


# =========================================
# FILE SIZE ERROR HANDLER
# =========================================

@app.errorhandler(413)
def file_too_large(error):
    return jsonify({
        "error": "PDF file is too large. Maximum size is 10 MB."
    }), 413


# =========================================
# RUN FLASK SERVER
# =========================================

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=os.getenv("FLASK_DEBUG", "false").lower() == "true"
    )
