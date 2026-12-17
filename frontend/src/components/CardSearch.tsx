import { useState } from "react";
import type { FormEvent } from "react";
import { searchCards } from "../api/cards";
import AddCardForm from "./AddCardForm";
import type { Card } from "../api/cards";
import "./CardSearch.css";

interface CardSearchProps {
  onCardAdded?: () => void;
}

function CardSearch({ onCardAdded }: CardSearchProps) {
  const [name, setName] = useState("");
  const [searchTerm, setSearchTerm] = useState("");
  const [cards, setCards] = useState<Card[]>([]);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [searched, setSearched] = useState(false);
  const [hasNextPage, setHasNextPage] = useState(false);

  // Retrieve a page of matching Pokemon cards
  async function loadCards(query: string, pageNumber: number) {
    if (loading) return;

    setLoading(true);
    setError("");

    try {
      const results = await searchCards(query, pageNumber);

      // Keep the current results if there are no more pages
      if (pageNumber > 1 && results.length === 0) {
        setHasNextPage(false);
        return;
      }

      setCards(results);
      setPage(pageNumber);
      setSearchTerm(query);
      setSearched(true);
      setHasNextPage(results.length === 20);
    } catch {
      setError("Unable to search for cards.");
    } finally {
      setLoading(false);
    }
  }

  function handleSearch(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!name.trim() || loading) {
      return;
    }

    // Start each new search from the first page
    setCards([]);
    setSearched(false);
    void loadCards(name.trim(), 1);
  }

  return (
    <section className="card-search">
      <h2>Search Cards</h2>

      <form className="search-form" onSubmit={handleSearch}>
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

      {/* Display the search results */}
      <div className="card-grid">
        {cards.map((card) => (
          <article className="pokemon-card" key={card.id}>
            {card.image_url ? (
              <img src={card.image_url} alt={card.name} loading="lazy" />
            ) : (
              <div className="missing-image">Image unavailable</div>
            )}

            <h3>{card.name}</h3>
            <p>Card Number: {card.card_number}</p>

            <AddCardForm cardId={card.id} onCardAdded={onCardAdded} />
          </article>
        ))}
      </div>

      {/* Navigate between pages of search results */}
      {cards.length > 0 && (
        <div className="pagination">
          <button
            disabled={page === 1 || loading}
            onClick={() => loadCards(searchTerm, page - 1)}
          >
            Previous
          </button>

          <span>Page {page}</span>

          <button
            disabled={!hasNextPage || loading}
            onClick={() => loadCards(searchTerm, page + 1)}
          >
            Next
          </button>
        </div>
      )}
    </section>
  );
}

export default CardSearch;
