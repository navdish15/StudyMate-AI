import { useCallback, useEffect, useMemo, useState } from "react";
import ChatPage from "./ChatPage";
import "../styles/Upload.css";

const API_URL = "http://127.0.0.1:5000";

function UploadPage({ user, token, onLogout }) {
  const [file, setFile] = useState(null);
  const [documents, setDocuments] = useState([]);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [selectedDocument, setSelectedDocument] = useState(null);

  const [summaryData, setSummaryData] = useState(null);
  const [summarizingDocumentId, setSummarizingDocumentId] = useState(null);
  const [summaryError, setSummaryError] = useState("");

  const [quizData, setQuizData] = useState(null);
  const [generatingQuizDocumentId, setGeneratingQuizDocumentId] =
    useState(null);
  const [quizError, setQuizError] = useState("");
  const [selectedAnswers, setSelectedAnswers] = useState({});
  const [quizResult, setQuizResult] = useState(null);
  const [submittingQuiz, setSubmittingQuiz] = useState(false);

  // JWT authorization header
  const authHeaders = useMemo(
    () => ({
      Authorization: `Bearer ${token}`,
    }),
    [token],
  );

  // Fetch documents
  const fetchDocuments = useCallback(async () => {
    try {
      const response = await fetch(`${API_URL}/documents/${user.id}`, {
        headers: authHeaders,
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || "Unable to load documents.");
      }

      setDocuments(data);
      setError("");
    } catch (err) {
      setError(err.message);
    }
  }, [user.id, authHeaders]);

  // Load documents when dashboard opens
  useEffect(() => {
    let cancelled = false;

    const loadDocuments = async () => {
      try {
        const response = await fetch(`${API_URL}/documents/${user.id}`, {
          headers: authHeaders,
        });

        const data = await response.json();

        if (!response.ok) {
          throw new Error(data.error || "Unable to load documents.");
        }

        if (!cancelled) {
          setDocuments(data);
          setError("");
        }
      } catch (err) {
        if (!cancelled) {
          setError(err.message);
        }
      }
    };

    loadDocuments();

    return () => {
      cancelled = true;
    };
  }, [user.id, authHeaders]);

  // Upload PDF
  const handleUpload = async (event) => {
    event.preventDefault();

    setMessage("");
    setError("");

    if (!file) {
      setError("Please select a PDF file.");
      return;
    }

    if (
      file.type !== "application/pdf" &&
      !file.name.toLowerCase().endsWith(".pdf")
    ) {
      setError("Only PDF files are allowed.");
      return;
    }

    const formData = new FormData();
    formData.append("file", file);
    formData.append("user_id", user.id);

    setLoading(true);

    try {
      const response = await fetch(`${API_URL}/upload`, {
        method: "POST",
        headers: authHeaders,
        body: formData,
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || "Upload failed.");
      }

      setMessage(data.message);
      setFile(null);
      event.target.reset();

      await fetchDocuments();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  // Generate PDF summary
  const handleSummarize = async (document) => {
    setSummaryData(null);
    setSummaryError("");
    setQuizError("");
    setSummarizingDocumentId(document.id);

    try {
      const response = await fetch(`${API_URL}/summarize`, {
        method: "POST",
        headers: {
          ...authHeaders,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          user_id: user.id,
          document_id: document.id,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || "Unable to summarize this document.");
      }

      setSummaryData(data);
    } catch (err) {
      setSummaryError(err.message);
    } finally {
      setSummarizingDocumentId(null);
    }
  };

  // Generate quiz
  const handleGenerateQuiz = async (document) => {
    setQuizData(null);
    setQuizError("");
    setSummaryError("");
    setSelectedAnswers({});
    setQuizResult(null);
    setGeneratingQuizDocumentId(document.id);

    try {
      const response = await fetch(`${API_URL}/generate-quiz`, {
        method: "POST",
        headers: {
          ...authHeaders,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          user_id: user.id,
          document_id: document.id,
          number_of_questions: 5,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || "Unable to generate quiz.");
      }

      setQuizData(data);
    } catch (err) {
      setQuizError(err.message);
    } finally {
      setGeneratingQuizDocumentId(null);
    }
  };

  // Select quiz answer
  const handleAnswerChange = (questionId, optionId) => {
    if (quizResult || submittingQuiz) return;

    setSelectedAnswers((previousAnswers) => ({
      ...previousAnswers,
      [questionId]: optionId,
    }));
  };

  // Submit quiz
  const handleSubmitQuiz = async () => {
    if (!quizData || submittingQuiz || quizResult) return;

    const totalQuestions = quizData.questions.length;
    const answeredQuestions = Object.keys(selectedAnswers).length;

    if (answeredQuestions !== totalQuestions) {
      setQuizError("Please answer all questions before submitting.");
      return;
    }

    setQuizError("");
    setSubmittingQuiz(true);

    try {
      const response = await fetch(`${API_URL}/submit-quiz`, {
        method: "POST",
        headers: {
          ...authHeaders,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          user_id: user.id,
          document_id: quizData.document_id,
          quiz_id: quizData.quiz_id,
          answers: Object.fromEntries(
            quizData.questions.map((question) => [
              question.id,
              selectedAnswers[question.id],
            ]),
          ),
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || "Unable to submit quiz.");
      }

      setQuizResult(data);
    } catch (err) {
      setQuizError(err.message);
    } finally {
      setSubmittingQuiz(false);
    }
  };

  const closeQuiz = () => {
    setQuizData(null);
    setSelectedAnswers({});
    setQuizResult(null);
    setQuizError("");
  };

  // Open Ask AI page
  if (selectedDocument) {
    return (
      <ChatPage
        user={user}
        token={token}
        document={selectedDocument}
        onBack={() => setSelectedDocument(null)}
      />
    );
  }

  return (
    <div className="upload-page">
      <header className="upload-header">
        <div className="brand-section">
          <div className="brand-icon">S</div>
          <div>
            <h1>StudyMate AI</h1>
            <p>Your personal study assistant</p>
          </div>
        </div>

        <div className="user-section">
          <div className="user-avatar">
            {(user.name || "S").charAt(0).toUpperCase()}
          </div>
          <div className="user-details">
            <span className="user-name">{user.name}</span>
            <span className="user-role">Student account</span>
          </div>
          <button className="logout-button" onClick={onLogout}>
            Logout
          </button>
        </div>
      </header>

      <main className="upload-container">
        <section className="welcome-section">
          <div>
            <span className="welcome-label">STUDENT WORKSPACE</span>
            <h2>Welcome back, {user.name}!</h2>
            <p>
              Upload your study materials and use AI tools to learn smarter.
            </p>
          </div>
          <div className="welcome-decoration" aria-hidden="true">
            <span>✦</span>
            <span>✧</span>
            <span>✦</span>
          </div>
        </section>

        <section className="dashboard-stats">
          <div className="stat-card">
            <div className="stat-icon documents-icon">▤</div>
            <div>
              <span className="stat-value">{documents.length}</span>
              <span className="stat-label">Uploaded documents</span>
            </div>
          </div>

          <div className="stat-card">
            <div className="stat-icon summary-icon">✧</div>
            <div>
              <span className="stat-value">AI</span>
              <span className="stat-label">PDF summaries</span>
            </div>
          </div>

          <div className="stat-card">
            <div className="stat-icon quiz-icon">✓</div>
            <div>
              <span className="stat-value">AI</span>
              <span className="stat-label">Practice quizzes</span>
            </div>
          </div>
        </section>

        <section className="upload-card">
          <div className="section-heading">
            <div>
              <span className="section-eyebrow">GET STARTED</span>
              <h2>Upload your study material</h2>
              <p>Start by uploading a PDF from your computer.</p>
            </div>
            <div className="upload-heading-icon">↑</div>
          </div>

          <form onSubmit={handleUpload}>
            <label className="upload-dropzone">
              <input
                type="file"
                accept=".pdf,application/pdf"
                onChange={(event) => {
                  setFile(event.target.files[0] || null);
                  setMessage("");
                  setError("");
                }}
              />

              <span className="upload-file-icon">PDF</span>
              <strong>
                {file ? file.name : "Choose a PDF file to upload"}
              </strong>
              <span className="upload-hint">
                {file
                  ? "Your file is ready to upload."
                  : "Select a PDF from your device"}
              </span>
              <span className="browse-file-text">Browse files</span>
            </label>

            {file && (
              <div className="selected-file">
                <span>Selected file</span>
                <strong>{file.name}</strong>
              </div>
            )}

            <button
              className="upload-submit-button"
              type="submit"
              disabled={loading}
            >
              {loading ? "Uploading and processing..." : "Upload document"}
              {!loading && <span>→</span>}
            </button>
          </form>

          {message && (
            <div className="status-message success-message">
              <span>✓</span>
              {message}
            </div>
          )}

          {error && (
            <div className="status-message error-message">
              <span>!</span>
              {error}
            </div>
          )}
        </section>

        <section className="documents-card">
          <div className="documents-heading">
            <div>
              <span className="section-eyebrow">YOUR LIBRARY</span>
              <h2>My study documents</h2>
              <p>Open a document or choose an AI learning tool.</p>
            </div>
            <span className="document-count">
              {documents.length}{" "}
              {documents.length === 1 ? "document" : "documents"}
            </span>
          </div>

          {documents.length === 0 ? (
            <div className="empty-state">
              <div className="empty-icon">▤</div>
              <h3>Your library is empty</h3>
              <p>Upload your first PDF to start learning with StudyMate AI.</p>
            </div>
          ) : (
            <div className="document-list">
              {documents.map((document) => (
                <article className="document-item" key={document.id}>
                  <div className="document-main">
                    <div className="document-icon">PDF</div>
                    <div className="document-info">
                      <strong title={document.file_name}>
                        {document.file_name}
                      </strong>
                      <p>Document ID: {document.id}</p>
                    </div>
                  </div>

                  <div className="document-actions">
                    <button
                      className="action-button ask-ai-button"
                      onClick={() => setSelectedDocument(document)}
                    >
                      <span>✧</span> Ask AI
                    </button>

                    <button
                      className="action-button summarize-button"
                      onClick={() => handleSummarize(document)}
                      disabled={summarizingDocumentId !== null}
                    >
                      <span>▤</span>
                      {summarizingDocumentId === document.id
                        ? "Summarizing..."
                        : "Summarize"}
                    </button>

                    <button
                      className="action-button generate-quiz-button"
                      onClick={() => handleGenerateQuiz(document)}
                      disabled={generatingQuizDocumentId !== null}
                    >
                      <span>✓</span>
                      {generatingQuizDocumentId === document.id
                        ? "Generating..."
                        : "Generate quiz"}
                    </button>
                  </div>
                </article>
              ))}
            </div>
          )}

          {summaryError && (
            <div className="status-message error-message result-error">
              {summaryError}
            </div>
          )}

          {summaryData && (
            <section className="summary-result">
              <div className="result-heading">
                <div>
                  <span className="section-eyebrow">AI GENERATED OVERVIEW</span>
                  <h2>PDF Summary</h2>
                  <p>{summaryData.file_name}</p>
                  <span className="result-meta">
                    {summaryData.pages_processed} pages processed
                  </span>
                </div>

                <button
                  className="close-result-button"
                  onClick={() => setSummaryData(null)}
                >
                  Close ✕
                </button>
              </div>

              <div className="summary-content">
                <h3>Document overview</h3>
                <p>{summaryData.summary}</p>
              </div>

              <div className="key-points-section">
                <h3>Key takeaways</h3>

                {summaryData.key_points?.length > 0 ? (
                  <ol>
                    {summaryData.key_points.map((point, index) => (
                      <li key={index}>{point}</li>
                    ))}
                  </ol>
                ) : (
                  <p>No key points were found.</p>
                )}
              </div>
            </section>
          )}

          {quizError && (
            <div className="status-message error-message result-error">
              {quizError}
            </div>
          )}

          {quizData && (
            <section className="quiz-result">
              <div className="result-heading">
                <div>
                  <span className="section-eyebrow">TEST YOUR KNOWLEDGE</span>
                  <h2>{quizResult ? "Quiz results" : "Generated quiz"}</h2>
                  <p>{quizData.file_name}</p>
                  <span className="result-meta">
                    {quizData.pages_processed} pages processed ·{" "}
                    {quizData.questions_generated} questions generated
                  </span>
                </div>

                <button className="close-result-button" onClick={closeQuiz}>
                  Close ✕
                </button>
              </div>

              {quizResult && (
                <div className="quiz-score-card">
                  <span className="score-caption">YOUR FINAL SCORE</span>
                  <h3>{quizResult.score}%</h3>
                  <p>
                    {quizResult.correct_answers} out of{" "}
                    {quizResult.total_questions} answers correct
                  </p>
                  <div className="score-details">
                    <span className="score-correct">
                      ✓ {quizResult.correct_answers} correct
                    </span>
                    <span className="score-wrong">
                      ✕ {quizResult.wrong_answers} incorrect
                    </span>
                  </div>
                </div>
              )}

              <div className="quiz-question-list">
                {quizData.questions.map((question, index) => {
                  const questionResult = quizResult?.results?.find(
                    (result) => result.question_id === question.id,
                  );

                  return (
                    <article className="quiz-question" key={question.id}>
                      <div className="question-topline">
                        <span className="question-number">
                          QUESTION {index + 1}
                        </span>

                        {questionResult && (
                          <span
                            className={
                              questionResult.is_correct
                                ? "quiz-correct-label"
                                : "quiz-wrong-label"
                            }
                          >
                            {questionResult.is_correct
                              ? "Correct"
                              : "Incorrect"}
                          </span>
                        )}
                      </div>

                      <h3>{question.question}</h3>

                      <div className="quiz-options">
                        {question.options.map((option) => {
                          const isSelected =
                            selectedAnswers[question.id] === option.id;

                          const isCorrectOption =
                            questionResult?.correct_answer === option.id;

                          let optionClass = "quiz-option";

                          if (questionResult && isCorrectOption) {
                            optionClass += " quiz-option-correct";
                          } else if (
                            questionResult &&
                            isSelected &&
                            !questionResult.is_correct
                          ) {
                            optionClass += " quiz-option-wrong";
                          } else if (isSelected) {
                            optionClass += " quiz-option-selected";
                          }

                          return (
                            <label className={optionClass} key={option.id}>
                              <input
                                type="radio"
                                name={`question-${question.id}`}
                                value={option.id}
                                checked={isSelected}
                                onChange={() =>
                                  handleAnswerChange(question.id, option.id)
                                }
                                disabled={Boolean(quizResult) || submittingQuiz}
                              />

                              <span className="option-letter">{option.id}</span>
                              <span className="option-text">{option.text}</span>

                              {questionResult && isCorrectOption && (
                                <span className="option-feedback">
                                  Correct answer
                                </span>
                              )}

                              {questionResult &&
                                isSelected &&
                                !questionResult.is_correct && (
                                  <span className="option-feedback">
                                    Your answer
                                  </span>
                                )}
                            </label>
                          );
                        })}
                      </div>

                      {questionResult && (
                        <div className="quiz-explanation">
                          <p>
                            <strong>Your answer:</strong>{" "}
                            {questionResult.selected_answer}.{" "}
                            {questionResult.selected_option_text}
                          </p>

                          {!questionResult.is_correct && (
                            <p>
                              <strong>Correct answer:</strong>{" "}
                              {questionResult.correct_answer}.{" "}
                              {questionResult.correct_option_text}
                            </p>
                          )}

                          <p>
                            <strong>Explanation:</strong>{" "}
                            {questionResult.explanation}
                          </p>
                        </div>
                      )}
                    </article>
                  );
                })}
              </div>

              {!quizResult && (
                <div className="quiz-submit-area">
                  <p>
                    {Object.keys(selectedAnswers).length} of{" "}
                    {quizData.questions.length} questions answered
                  </p>
                  <button
                    className="quiz-submit-button"
                    onClick={handleSubmitQuiz}
                    disabled={submittingQuiz}
                  >
                    {submittingQuiz ? "Checking answers..." : "Submit quiz"}
                    {!submittingQuiz && <span>→</span>}
                  </button>
                </div>
              )}
            </section>
          )}
        </section>

        <footer className="dashboard-footer">
          <p>StudyMate AI · Your personal student learning assistant</p>
        </footer>
      </main>
    </div>
  );
}

export default UploadPage;
