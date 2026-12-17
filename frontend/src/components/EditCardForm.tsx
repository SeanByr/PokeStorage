import { useState } from "react";
import type { FormEvent } from "react";
import { updateCard } from "../api/collection";
import type { CollectionCard, CollectionItem } from "../api/collection";

interface EditCardFormProps {
  card: CollectionCard;
  onSaved: (item: CollectionItem) => void;
  onCancel: () => void;
}

function EditCardForm({ card, onSaved, onCancel }: EditCardFormProps) {
  // Populate the form with the existing card information
  const [quantity, setQuantity] = useState(String(card.quantity));
  const [grade, setGrade] = useState(card.psa_grade?.toString() ?? "");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    const amount = Number(quantity);

    if (!Number.isInteger(amount) || amount < 1 || loading) {
      return;
    }

    setLoading(true);
    setError("");

    try {
      const updatedCard = await updateCard(card.id, {
        quantity: amount,
        psa_grade: grade === "" ? null : Number(grade),
      });

      onSaved(updatedCard);
    } catch (error) {
      setError(
        error instanceof Error ? error.message : "Unable to update card.",
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <form className="add-card-form" onSubmit={handleSubmit}>
      <label>
        Quantity
        <input
          type="number"
          min="1"
          max="2147483647"
          step="1"
          required
          disabled={loading}
          value={quantity}
          onChange={(event) => setQuantity(event.target.value)}
        />
      </label>

      <label>
        PSA Grade
        <select
          value={grade}
          disabled={loading}
          onChange={(event) => setGrade(event.target.value)}
        >
          <option value="">Not Graded</option>

          {Array.from({ length: 10 }, (_, index) => (
            <option key={index + 1} value={index + 1}>
              PSA {index + 1}
            </option>
          ))}
        </select>
      </label>

      <button type="submit" disabled={loading}>
        {loading ? "Saving..." : "Save"}
      </button>

      <button type="button" onClick={onCancel} disabled={loading}>
        Cancel
      </button>

      {error && (
        <p className="error-message" role="alert">
          {error}
        </p>
      )}
    </form>
  );
}

export default EditCardForm;
