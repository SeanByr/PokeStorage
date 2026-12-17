import { fireEvent, render, screen } from "@testing-library/react";
import { beforeEach, expect, test, vi } from "vitest";
import { searchCards } from "../api/cards";
import CardSearch from "./CardSearch";

// Mock the backend API service
vi.mock("../api/cards", () => ({
  searchCards: vi.fn(),
}));

beforeEach(() => {
  vi.resetAllMocks();
});

test("displays the card search form", () => {
  render(<CardSearch />);

  expect(
    screen.getByPlaceholderText("Search Pokemon cards"),
  ).toBeInTheDocument();

  expect(screen.getByRole("button", { name: "Search" })).toBeInTheDocument();
});

test("displays matching Pokemon cards", async () => {
  vi.mocked(searchCards).mockResolvedValue([
    {
      id: "base1-58",
      name: "Pikachu",
      card_number: "58",
      image_url: null,
    },
  ]);

  render(<CardSearch />);

  fireEvent.change(screen.getByPlaceholderText("Search Pokemon cards"), {
    target: { value: "Pikachu" },
  });

  fireEvent.click(screen.getByRole("button", { name: "Search" }));

  expect(await screen.findByText("Pikachu")).toBeInTheDocument();
  expect(searchCards).toHaveBeenCalledWith("Pikachu", 1);
});

test("displays a message when no cards are found", async () => {
  vi.mocked(searchCards).mockResolvedValue([]);

  render(<CardSearch />);

  fireEvent.change(screen.getByPlaceholderText("Search Pokemon cards"), {
    target: { value: "FakePokemon" },
  });

  fireEvent.click(screen.getByRole("button", { name: "Search" }));

  expect(await screen.findByText("No cards found.")).toBeInTheDocument();
});

test("prevents empty searches", () => {
  render(<CardSearch />);

  fireEvent.click(screen.getByRole("button", { name: "Search" }));

  expect(searchCards).not.toHaveBeenCalled();
});

test("displays an error when the search fails", async () => {
  vi.mocked(searchCards).mockRejectedValue(new Error("API unavailable"));

  render(<CardSearch />);

  fireEvent.change(screen.getByPlaceholderText("Search Pokemon cards"), {
    target: { value: "Pikachu" },
  });

  fireEvent.click(screen.getByRole("button", { name: "Search" }));

  expect(
    await screen.findByText("Unable to search for cards."),
  ).toBeInTheDocument();
});
