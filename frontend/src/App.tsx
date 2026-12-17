import { useEffect, useState } from "react";

import AuthForm from "./components/AuthForm";
import CardSearch from "./components/CardSearch";
import Collection from "./components/Collection";
import { getCurrentUser, logout } from "./api/auth";
import type { User } from "./api/auth";

import "./App.css";

function App() {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  // Refresh the collection when a card is added
  const [collectionVersion, setCollectionVersion] = useState(0);

  // Restore an existing session when the application loads
  useEffect(() => {
    getCurrentUser()
      .then(setUser)
      .catch(() => setError("Unable to connect to the server"))
      .finally(() => setLoading(false));
  }, []);

  async function handleLogout() {
    try {
      await logout();
      setUser(null);
      setError("");
    } catch {
      setError("Unable to log out");
    }
  }

  if (loading) {
    return <p className="loading">Loading...</p>;
  }

  if (!user && error) {
    return (
      <main className="dashboard">
        <h1>My Collection</h1>
        <p>Manage your Pokémon card collection.</p>

        {error && <p role="alert">{error}</p>}

        <Collection key={collectionVersion} />

        <CardSearch
          onCardAdded={() => setCollectionVersion((version) => version + 1)}
        />
      </main>
    );
  }

  if (!user) {
    return <AuthForm onLogin={setUser} />;
  }

  return (
    <>
      <header className="navbar">
        <div className="brand">
          <span className="brand-icon" aria-hidden="true" />
          PokeStorage
        </div>

        <div className="account">
          <span>{user.email}</span>

          <button className="logout-button" onClick={handleLogout}>
            Log out
          </button>
        </div>
      </header>

      <main className="dashboard">
        <h1>My Collection</h1>
        <p>Manage your Pokémon card collection.</p>

        {error && <p role="alert">{error}</p>}

        <CardSearch />
      </main>
    </>
  );
}

export default App;
