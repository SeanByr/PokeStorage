import { useState } from "react";
import type { FormEvent } from "react";
import { addCard } from "../api/collection";

interface AddCardFormProps {
  cardId: string;
  onCardAdded?: () => void;
}

function AddCardForm({ cardId, onCardAdded }: AddCardFormProps) {
  const [quantity, setQuantity] = useState("1");
  const [grade, setGrade] = useState("");
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    const amount = Number(quantity);

    if (!Number.isInteger(amount) || amount < 1 || loading) {
      return;
    }

    setLoading(true);
    setMessage("");
    setError("");

    try {
      await addCard({
        card_id: cardId,
        quantity: amount,
        psa_grade: grade === "" ? null : Number(grade),
      });

      setMessage("Card added!");
      // Notify the dashboard that the collection has changed
      onCardAdded?.();

      // Reset the form after successfully adding a card
      setQuantity("1");
      setGrade("");
    } catch {
      setError("Unable to add card.");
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
          onChange={(event) => {
            setQuantity(event.target.value);
            setMessage("");
            setError("");
          }}
        />
      </label>

      <label>
        PSA Grade
        <select
          value={grade}
          disabled={loading}
          onChange={(event) => {
            setGrade(event.target.value);
            setMessage("");
            setError("");
          }}
        >
          <option value="">Not Graded</option>

          {/* Generate PSA grades from 1 to 10 */}
          {Array.from({ length: 10 }, (_, index) => (
            <option key={index + 1} value={index + 1}>
              PSA {index + 1}
            </option>
          ))}
        </select>
      </label>

      <button type="submit" disabled={loading}>
        {loading ? "Adding..." : "Add to Collection"}
      </button>

      {message && (
        <p className="success-message" role="status">
          {message}
        </p>
      )}

      {error && (
        <p className="error-message" role="alert">
          {error}
        </p>
      )}
    </form>
  );
}

export default AddCardForm;
