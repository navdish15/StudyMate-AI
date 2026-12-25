# StudyMate AI 📚

**An AI-powered study assistant that helps students learn from their PDF documents.**

StudyMate AI is a full-stack Generative AI project that allows students to upload study materials, generate summaries, ask questions, and create quizzes based on their documents.

## Features

- **User Authentication:** Student registration and login with password hashing and JWT authentication.
- **PDF Upload:** Upload and extract text from PDF documents.
- **AI Summarization:** Generate summaries of uploaded study materials.
- **RAG-Based Chatbot:** Ask questions about uploaded documents and receive context-based answers with sources.
- **Quiz Generation:** Automatically generate quizzes from study materials.
- **Quiz Submission:** Submit answers and evaluate quiz performance.
- **Chat History:** Access previous conversations.
- **Data Isolation:** Keep each user's documents and conversations separate.
- **PDF Validation:** Validate uploaded PDF files.

## Technology Stack

| Component       | Technologies                         |
| --------------- | ------------------------------------ |
| Frontend        | React.js, CSS                        |
| Backend         | Python, Flask                        |
| Database        | MySQL                                |
| Authentication  | JWT                                  |
| PDF Processing  | PyPDF                                |
| AI Architecture | Retrieval-Augmented Generation (RAG) |
| Embeddings      | Python embedding module              |
| Vector Search   | Vector store                         |

## Project Structure

```text
StudyMate-AI/
│
├── backend/
│   ├── app.py
│   ├── db.py
│   ├── embeddings.py
│   ├── vector_store.py
│   └── ...
│
├── frontend/
│   ├── src/
│   ├── public/
│   └── ...
│
├── requirements.txt
├── check_libraries.py
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd StudyMate-AI
```

### 2. Backend setup

```bash
cd backend
python -m venv venv
```

Activate the environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r ../requirements.txt
```

### 3. Environment configuration

Create a `.env` file inside the backend folder.

Configure your MySQL connection details, JWT secret, and other required settings using the variable names expected by your backend code.

Never upload your real `.env` file to GitHub.

### 4. Database setup

Install and start MySQL.

Create the database and tables required by the application using your database configuration.

### 5. Start the backend

From the backend directory:

```bash
python app.py
```

### 6. Start the frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local URL displayed by Vite in your browser.

## Application Workflow

1. Register or log in as a student.
2. Upload a PDF study document.
3. Generate a summary.
4. Ask questions about the uploaded document.
5. Receive answers with relevant document sources.
6. Generate a quiz.
7. Submit answers and review the result.

## Security

- Password hashing
- JWT-based authentication
- Protected API endpoints
- User-specific document access
- Parameterized database queries
- PDF file validation
- Upload size restrictions
- Environment-based secret configuration

## Future Improvements

- Support additional document formats.
- Improve answer evaluation.
- Add study progress tracking.
- Add more personalized learning features.
- Deploy the application to a cloud platform.

## Project Purpose

StudyMate AI was developed as a practical Generative AI project to explore document processing, embeddings, vector search, Retrieval-Augmented Generation, backend API development, database integration, and React frontend development.

**Built as a learning and portfolio project.**
