import { useEffect, useState } from "react";
import "../styles/Chat.css";

const API_URL = "http://127.0.0.1:5000";

function ChatPage({ user, token, document, onBack }) {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [historyLoading, setHistoryLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelled = false;

    async function loadChatHistory() {
      setHistoryLoading(true);
      setError("");

      try {
        const response = await fetch(
          `${API_URL}/chat-history/${user.id}/${document.id}`,
          {
            headers: {
              Authorization: `Bearer ${token}`,
            },
          },
        );

        const data = await response.json();

        if (!response.ok) {
          throw new Error(data.error || "Unable to load chat history.");
        }

        if (!cancelled) {
          setMessages(
            data.map((conversation) => ({
              id: conversation.id,
              question: conversation.question,
              answer: conversation.answer,
              sources: Array.isArray(conversation.sources)
                ? conversation.sources
                : [],
            })),
          );
        }
      } catch (err) {
        if (!cancelled) {
          setError(err.message);
        }
      } finally {
        if (!cancelled) {
          setHistoryLoading(false);
        }
      }
    }

    loadChatHistory();

    return () => {
      cancelled = true;
    };
  }, [user.id, document.id, token]);

  const handleAsk = async (event) => {
    event.preventDefault();

    const currentQuestion = question.trim();

    if (!currentQuestion || loading || historyLoading) {
      return;
    }

    setError("");
    setLoading(true);
    setQuestion("");

    try {
      const response = await fetch(`${API_URL}/ask`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          user_id: user.id,
          document_id: document.id,
          question: currentQuestion,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || "Unable to get an answer.");
      }

      setMessages((previousMessages) => [
        ...previousMessages,
        {
          id: data.chat_id,
          question: data.question,
          answer: data.answer,
          sources: Array.isArray(data.sources) ? data.sources : [],
        },
      ]);
    } catch (err) {
      setError(err.message);
      setQuestion(currentQuestion);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="chat-page">
      <header className="chat-header">
        <div className="chat-header-left">
          <button className="back-button" onClick={onBack}>
            ← Back
          </button>

          <div>
            <h1>StudyMate AI</h1>
            <p>Student Learning Assistant</p>
          </div>
        </div>

        <div className="chat-user">Welcome, {user.name}</div>
      </header>

      <main className="chat-container">
        <section className="chat-document-info">
          <span className="chat-pdf-icon">PDF</span>

          <div>
            <h2>{document.file_name}</h2>
            <p>Document ID: {document.id}</p>
          </div>
        </section>

        <section className="chat-card">
          <div className="chat-title">
            <h2>Ask StudyMate AI</h2>
            <p>Ask questions about your uploaded study material.</p>
          </div>

          <div className="chat-messages">
            {historyLoading && (
              <div className="loading-message">
                Loading your previous conversations...
              </div>
            )}

            {!historyLoading && messages.length === 0 && (
              <div className="chat-welcome">
                <h3>Hello, {user.name}!</h3>
                <p>
                  I'm ready to help you understand your PDF. Type your question
                  below to get started.
                </p>
              </div>
            )}

            {!historyLoading &&
              messages.map((message, index) => (
                <div className="message-group" key={message.id || index}>
                  <div className="question-message">
                    <strong>You</strong>
                    <p>{message.question}</p>
                  </div>

                  <div className="answer-message">
                    <strong>StudyMate AI</strong>

                    <p className="answer-text">{message.answer}</p>

                    {message.sources.length > 0 && (
                      <div className="source-section">
                        <h4>Sources</h4>

                        {message.sources.map((source, sourceIndex) => (
                          <div
                            className="source-item"
                            key={`${source.file_name}-${source.page_number}-${sourceIndex}`}
                          >
                            <span>{source.file_name}</span>
                            <span>Page {source.page_number}</span>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              ))}

            {loading && (
              <div className="loading-message">
                StudyMate AI is finding an answer...
              </div>
            )}
          </div>

          {error && <p className="chat-error">{error}</p>}

          <form className="chat-form" onSubmit={handleAsk}>
            <input
              type="text"
              placeholder="Ask a question about this PDF..."
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              disabled={loading || historyLoading}
            />

            <button
              type="submit"
              disabled={loading || historyLoading || !question.trim()}
            >
              {loading ? "Thinking..." : "Ask"}
            </button>
          </form>

          <p className="chat-note">
            Answers are based on the selected PDF and include source pages.
          </p>
        </section>
      </main>
    </div>
  );
}

export default ChatPage;
