import { useState } from "react";
import UploadPage from "./pages/UploadPage";
import "./styles/Auth.css";

const API_URL = "http://127.0.0.1:5000";

function getSavedUser() {
  try {
    const savedUser = localStorage.getItem("studymate_user");
    return savedUser ? JSON.parse(savedUser) : null;
  } catch {
    return null;
  }
}

function App() {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const [user, setUser] = useState(getSavedUser);
  const [token, setToken] = useState(
    () => localStorage.getItem("studymate_token") || "",
  );

  const [isRegistering, setIsRegistering] = useState(false);
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleRegister(e) {
    e.preventDefault();

    setError("");
    setSuccess("");

    if (!name.trim() || !email.trim() || !password) {
      setError("Please fill in all fields.");
      return;
    }

    if (password.length < 8) {
      setError("Password must contain at least 8 characters.");
      return;
    }

    try {
      setLoading(true);

      const response = await fetch(`${API_URL}/register`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          name: name.trim(),
          email: email.trim(),
          password,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || data.message || "Registration failed.");
      }

      setSuccess("Account created successfully! Please log in.");
      setName("");
      setPassword("");
      setIsRegistering(false);
    } catch (err) {
      setError(err.message || "Unable to register. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  async function handleLogin(e) {
    e.preventDefault();

    setError("");
    setSuccess("");

    if (!email.trim() || !password) {
      setError("Please enter your email and password.");
      return;
    }

    try {
      setLoading(true);

      const response = await fetch(`${API_URL}/login`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          email: email.trim(),
          password,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || data.message || "Login failed.");
      }

      if (!data.user || !data.token) {
        throw new Error("The server did not return your login token.");
      }

      localStorage.setItem("studymate_user", JSON.stringify(data.user));
      localStorage.setItem("studymate_token", data.token);

      setUser(data.user);
      setToken(data.token);
    } catch (err) {
      setError(err.message || "Unable to log in. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  function handleLogout() {
    localStorage.removeItem("studymate_user");
    localStorage.removeItem("studymate_token");

    setUser(null);
    setToken("");
    setName("");
    setEmail("");
    setPassword("");
    setError("");
    setSuccess("");
    setIsRegistering(false);
  }

  function switchMode() {
    setIsRegistering((current) => !current);
    setError("");
    setSuccess("");
    setName("");
    setPassword("");
  }

  if (user && token) {
    return <UploadPage user={user} token={token} onLogout={handleLogout} />;
  }

  return (
    <div className="auth-layout">
      <section className="auth-hero">
        <div className="hero-grid"></div>
        <div className="hero-orb hero-orb-one"></div>
        <div className="hero-orb hero-orb-two"></div>

        <div className="hero-content">
          <div className="hero-brand">
            <div className="brand-logo">S</div>
            <span>StudyMate AI</span>
          </div>

          <div className="hero-main">
            <div className="hero-label">YOUR AI STUDY COMPANION</div>

            <h1>
              Study smarter.
              <br />
              Learn faster.
              <br />
              <span>Achieve more.</span>
            </h1>

            <p className="hero-description">
              Turn your study materials into an interactive learning experience.
              Upload your PDFs, ask questions, create summaries, and practice
              with AI-generated quizzes.
            </p>
          </div>

          <div className="hero-features">
            <div className="hero-feature">
              <div className="feature-icon">✦</div>
              <span>Chat with your study PDFs</span>
            </div>

            <div className="hero-feature">
              <div className="feature-icon">▤</div>
              <span>Generate smart study notes</span>
            </div>

            <div className="hero-feature">
              <div className="feature-icon">✓</div>
              <span>Practice with AI quizzes</span>
            </div>
          </div>

          <div className="hero-footer">Your learning journey starts here.</div>
        </div>
      </section>

      <main className="auth-main">
        <div className="auth-form-wrapper">
          <div className="auth-mobile-brand">
            <div className="brand-logo">S</div>
            <span>StudyMate AI</span>
          </div>

          <div className="auth-top-text">
            <h2>{isRegistering ? "Create your account" : "Welcome back!"}</h2>

            <p className="auth-description">
              {isRegistering
                ? "Join StudyMate AI and make learning easier."
                : "Sign in to continue your learning journey."}
            </p>
          </div>

          <form onSubmit={isRegistering ? handleRegister : handleLogin}>
            {isRegistering && (
              <div className="form-group">
                <label htmlFor="name">Full Name</label>
                <input
                  id="name"
                  type="text"
                  placeholder="Enter your full name"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  autoComplete="name"
                />
              </div>
            )}

            <div className="form-group">
              <label htmlFor="email">Email Address</label>
              <input
                id="email"
                type="email"
                placeholder="Enter your email address"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                autoComplete="email"
              />
            </div>

            <div className="form-group">
              <label htmlFor="password">Password</label>

              <div className="password-input-wrapper">
                <input
                  id="password"
                  type={showPassword ? "text" : "password"}
                  placeholder="Enter your password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  autoComplete={
                    isRegistering ? "new-password" : "current-password"
                  }
                />

                <button
                  type="button"
                  className="password-toggle"
                  onClick={() => setShowPassword((current) => !current)}
                >
                  {showPassword ? "Hide" : "Show"}
                </button>
              </div>

              {isRegistering && (
                <p className="password-hint">
                  Use at least 8 characters for your password.
                </p>
              )}
            </div>

            {error && <div className="auth-message auth-error">{error}</div>}

            {success && (
              <div className="auth-message auth-success">{success}</div>
            )}

            <button type="submit" className="auth-submit" disabled={loading}>
              {loading
                ? "Please wait..."
                : isRegistering
                  ? "Create Account"
                  : "Sign In"}
            </button>
          </form>

          <div className="auth-bottom-text">
            {isRegistering
              ? "Already have an account?"
              : "Don't have an account?"}

            <button type="button" onClick={switchMode}>
              {isRegistering ? "Login" : "Create Account"}
            </button>
          </div>

          <div className="auth-security-note">
            Secure access to your personal learning space.
          </div>
        </div>
      </main>
    </div>
  );
}

export default App;
