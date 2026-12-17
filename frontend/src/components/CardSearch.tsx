import { useState } from "react";
import type { FormEvent } from "react";
import { searchCards } from "../api/cards";
import type { Card } from "../api/cards";

function CardSearch() {
  const [name, setName] = useState("");
  const [cards, setCards] = useState<Card[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [searched, setSearched] = useState(false);

  async function handleSearch(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    // Prevent empty searches
    if (!name.trim() || loading) {
      return;
    }

    setLoading(true);
    setError("");
    setCards([]);
    setSearched(false);

    try {
      const results = await searchCards(name.trim());

      setCards(results);
      setSearched(true);
    } catch {
      setError("Unable to search for cards.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <section>
      <h2>Search Cards</h2>

      <form onSubmit={handleSearch}>
        <input
          type="text"
          placeholder="Search Pokemon cards"
          aria-label="Pokemon card name"
          value={name}
          onChange={(event) => setName(event.target.value)}
          maxLength={100}
        />

        <button type="submit" disabled={loading}>
          {loading ? "Searching..." : "Search"}
        </button>
      </form>

      {error && <p role="alert">{error}</p>}

      {searched && cards.length === 0 && <p>No cards found.</p>}

      {/* Display matching cards */}
      <div>
        {cards.map((card) => (
          <div key={card.id}>
            <h3>{card.name}</h3>
            <p>Card Number: {card.card_number}</p>
          </div>
        ))}
      </div>
    </section>
  );
}

export default CardSearch;
