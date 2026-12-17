import { useEffect, useState } from "react";
import { getCollection } from "../api/collection";
import type { CollectionCard } from "../api/collection";

function Collection() {
  const [cards, setCards] = useState<CollectionCard[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // Retrieve the collection when the component loads
  useEffect(() => {
    let active = true;

    async function loadCollection() {
      try {
        const results = await getCollection();

        if (active) {
          setCards(results);
        }
      } catch {
        if (active) {
          setError("Unable to load collection.");
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    }

    void loadCollection();

    // Ignore results if the component has been removed
    return () => {
      active = false;
    };
  }, []);

  if (loading) {
    return <p>Loading collection...</p>;
  }

  if (error) {
    return <p role="alert">{error}</p>;
  }

  if (cards.length === 0) {
    return <p>Your collection is empty.</p>;
  }

  return (
    <section className="collection">
      <div className="card-grid">
        {cards.map((card) => (
          <article className="pokemon-card" key={card.id}>
            {card.image_url ? (
              <img src={card.image_url} alt={card.name} loading="lazy" />
            ) : (
              <div className="missing-image">Image unavailable</div>
            )}

            <h3>{card.name}</h3>
            <p>{card.set_name}</p>
            <p>Card Number: {card.card_number}</p>
            <p>Quantity: {card.quantity}</p>

            <p>
              {card.psa_grade === null ? "Not Graded" : `PSA ${card.psa_grade}`}
            </p>
          </article>
        ))}
      </div>
    </section>
  );
}

export default Collection;
