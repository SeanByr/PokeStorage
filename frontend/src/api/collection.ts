// Information required to add a card to a collection
export interface AddCardRequest {
  card_id: string;
  quantity: number;
  psa_grade: number | null;
}

// Collection entry returned by the backend
export interface CollectionItem extends AddCardRequest {
  id: number;
}

// Add a card to the authenticated user's collection
export async function addCard(card: AddCardRequest): Promise<CollectionItem> {
  const response = await fetch("/api/collection", {
    method: "POST",
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(card),
  });

  if (!response.ok) {
    throw new Error("Unable to add card to collection");
  }

  return response.json();
}

// Collection entry including its associated card information
export interface CollectionCard extends CollectionItem {
  name: string;
  set_name: string;
  card_number: string;
  image_url: string | null;
}

// Retrieve the authenticated user's collection
export async function getCollection(): Promise<CollectionCard[]> {
  const response = await fetch("/api/collection", {
    credentials: "include",
  });

  if (!response.ok) {
    throw new Error("Unable to retrieve collection");
  }

  return response.json();
}

// Information that can be changed on a collection entry
export interface UpdateCardRequest {
  quantity: number;
  psa_grade: number | null;
}

// Update an existing card in the user's collection
export async function updateCard(
  id: number,
  card: UpdateCardRequest,
): Promise<CollectionItem> {
  const response = await fetch(`/api/collection/${id}`, {
    method: "PUT",
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(card),
  });

  if (response.status === 409) {
    throw new Error("You already own this card with that grade.");
  }

  if (!response.ok) {
    throw new Error("Unable to update card.");
  }

  return response.json();
}

// Remove a card from the user's collection
export async function deleteCard(id: number): Promise<void> {
  const response = await fetch(`/api/collection/${id}`, {
    method: "DELETE",
    credentials: "include",
  });

  if (!response.ok) {
    throw new Error("Unable to delete card.");
  }
}
