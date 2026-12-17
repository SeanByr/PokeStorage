import { useState } from "react";
import type { FormEvent } from "react";

import { login, register } from "../api/auth";
import type { User } from "../api/auth";

interface AuthFormProps {
  onLogin: (user: User) => void;
}

function AuthForm({ onLogin }: AuthFormProps) {
  const [isRegistering, setIsRegistering] = useState(false);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  // Switch between login and registration
  function toggleForm() {
    setIsRegistering(!isRegistering);
    setPassword("");
    setError("");
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    setError("");
    setLoading(true);

    try {
      const credentials = { email: email.trim(), password };

      // Automatically log in after registration
      if (isRegistering) {
        await register(credentials);
      }

      const user = await login(credentials);

      onLogin(user);
    } catch (error) {
      setError(error instanceof Error ? error.message : "Something went wrong");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="auth-page">
      <section className="auth-card">
        <div className="brand">
          <span className="brand-icon" aria-hidden="true" />
          PokeStorage
        </div>

        <h1>{isRegistering ? "Create an account" : "Welcome back"}</h1>

        <p className="subtitle">
          {isRegistering
            ? "Start organising your Pokémon card collection."
            : "Log in to manage your collection."}
        </p>

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="email">Email</label>

            <input
              id="email"
              type="email"
              placeholder="sean@example.com"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              autoComplete="email"
              maxLength={255}
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="password">Password</label>

            <input
              id="password"
              type="password"
              placeholder="Enter your password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              autoComplete={isRegistering ? "new-password" : "current-password"}
              minLength={isRegistering ? 15 : 1}
              maxLength={128}
              required
            />

            {isRegistering && <small>Minimum of 15 characters</small>}
          </div>

          {error && (
            <p className="error" role="alert">
              {error}
            </p>
          )}

          <button className="primary-button" type="submit" disabled={loading}>
            {loading
              ? "Please wait..."
              : isRegistering
                ? "Create account"
                : "Log in"}
          </button>
        </form>

        <p className="auth-switch">
          {isRegistering
            ? "Already have an account? "
            : "Don't have an account? "}

          <button type="button" onClick={toggleForm} disabled={loading}>
            {isRegistering ? "Log in" : "Register"}
          </button>
        </p>
      </section>
    </main>
  );
}

export default AuthForm;
