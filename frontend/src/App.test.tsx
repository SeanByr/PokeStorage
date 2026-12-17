import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";

import App from "./App";
import * as auth from "./api/auth";

vi.mock("./api/auth");

afterEach(() => {
  vi.resetAllMocks();
});

test("displays login form for unauthenticated users", async () => {
  vi.mocked(auth.getCurrentUser).mockResolvedValue(null);

  render(<App />);

  expect(
    await screen.findByRole("heading", { name: "Welcome back" }),
  ).toBeInTheDocument();
});

test("displays registration form", async () => {
  vi.mocked(auth.getCurrentUser).mockResolvedValue(null);

  render(<App />);

  fireEvent.click(await screen.findByText("Register"));

  expect(
    screen.getByRole("heading", { name: "Create an account" }),
  ).toBeInTheDocument();
});

test("displays authenticated user", async () => {
  vi.mocked(auth.getCurrentUser).mockResolvedValue({
    id: 1,
    email: "sean@example.com",
  });

  render(<App />);

  expect(await screen.findByText("sean@example.com")).toBeInTheDocument();
});

test("allows existing users to log in", async () => {
  vi.mocked(auth.getCurrentUser).mockResolvedValue(null);

  vi.mocked(auth.login).mockResolvedValue({
    id: 1,
    email: "sean@example.com",
  });

  render(<App />);

  fireEvent.change(await screen.findByLabelText("Email"), {
    target: { value: "sean@example.com" },
  });

  fireEvent.change(screen.getByLabelText("Password"), {
    target: { value: "MySecurePassword123" },
  });

  fireEvent.click(screen.getByRole("button", { name: "Log in" }));

  expect(await screen.findByText("sean@example.com")).toBeInTheDocument();
});

test("allows authenticated users to log out", async () => {
  vi.mocked(auth.getCurrentUser).mockResolvedValue({
    id: 1,
    email: "sean@example.com",
  });

  vi.mocked(auth.logout).mockResolvedValue(undefined);

  render(<App />);

  fireEvent.click(await screen.findByText("Log out"));

  expect(await screen.findByText("Welcome back")).toBeInTheDocument();
});

test("displays incorrect login credentials error", async () => {
  vi.mocked(auth.getCurrentUser).mockResolvedValue(null);

  vi.mocked(auth.login).mockRejectedValue(
    new Error("Invalid email or password"),
  );

  render(<App />);

  fireEvent.change(await screen.findByLabelText("Email"), {
    target: { value: "sean@example.com" },
  });

  fireEvent.change(screen.getByLabelText("Password"), {
    target: { value: "IncorrectPassword123" },
  });

  fireEvent.click(screen.getByRole("button", { name: "Log in" }));

  expect(
    await screen.findByText("Invalid email or password"),
  ).toBeInTheDocument();
});
