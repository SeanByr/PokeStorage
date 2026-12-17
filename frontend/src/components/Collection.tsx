import { useEffect, useState } from "react";
import { getCollection, deleteCard } from "../api/collection";
import type { CollectionCard, CollectionItem } from "../api/collection";
import EditCardForm from "./EditCardForm";

function Collection() {
  const [cards, setCards] = useState<CollectionCard[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [editingId, setEditingId] = useState<number | null>(null);
  const [deletingId, setDeletingId] = useState<number | null>(null);
  const [deleteError, setDeleteError] = useState("");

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

  // Update the displayed collection after a successful edit
  function handleCardUpdated(updatedCard: CollectionItem) {
    setCards((currentCards) =>
      currentCards.map((card) =>
        card.id === updatedCard.id ? { ...card, ...updatedCard } : card,
      ),
    );

    setEditingId(null);
  }

  // Confirm and remove a card from the collection
  async function handleDelete(card: CollectionCard) {
    const grade =
      card.psa_grade === null ? "Not Graded" : `PSA ${card.psa_grade}`;

    const confirmed = window.confirm(
      `Remove all ${card.quantity} copies of ${card.name} (${grade}) from your collection?`,
    );

    if (!confirmed) {
      return;
    }

    setDeletingId(card.id);
    setDeleteError("");

    try {
      await deleteCard(card.id);

      // Remove the deleted entry from the displayed collection
      setCards((currentCards) =>
        currentCards.filter((item) => item.id !== card.id),
      );
    } catch {
      setDeleteError("Unable to delete card.");
    } finally {
      setDeletingId(null);
    }
  }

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
      {deleteError && (
        <p className="error-message" role="alert">
          {deleteError}
        </p>
      )}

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

            {editingId === card.id ? (
              <EditCardForm
                card={card}
                onSaved={handleCardUpdated}
                onCancel={() => setEditingId(null)}
              />
            ) : (
              <>
                <p>Quantity: {card.quantity}</p>

                <p>
                  {card.psa_grade === null
                    ? "Not Graded"
                    : `PSA ${card.psa_grade}`}
                </p>

                <div className="card-actions">
                  <button
                    className="edit-button"
                    disabled={editingId !== null || deletingId !== null}
                    onClick={() => setEditingId(card.id)}
                  >
                    Edit
                  </button>

                  <button
                    className="delete-button"
                    disabled={editingId !== null || deletingId !== null}
                    onClick={() => handleDelete(card)}
                  >
                    {deletingId === card.id ? "Deleting..." : "Delete"}
                  </button>
                </div>
              </>
            )}
          </article>
        ))}
      </div>
    </section>
  );
}

export default Collection;
