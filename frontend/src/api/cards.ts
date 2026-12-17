// Represents a Pokemon card returned by the backend
export interface Card {
  id: string;
  name: string;
  card_number: string;
  image_url: string | null;
}

// Search for Pokemon cards by name
export async function searchCards(
  name: string,
  page: number = 1,
): Promise<Card[]> {
  const params = new URLSearchParams({
    name,
    page: page.toString(),
  });

  const response = await fetch(`/api/cards/search?${params}`, {
    credentials: "include",
  });

  if (!response.ok) {
    throw new Error("Unable to search for cards");
  }

  return response.json();
}
