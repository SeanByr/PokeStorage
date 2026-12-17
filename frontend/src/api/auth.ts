export interface User {
  id: number;
  email: string;
}

export interface Credentials {
  email: string;
  password: string;
}

// Register a new user
export async function register(credentials: Credentials): Promise<User> {
  const response = await fetch("/api/auth/register", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(credentials),
  });

  if (response.status === 409) {
    throw new Error("Email already registered");
  }

  if (!response.ok) {
    throw new Error("Unable to register. Check your details.");
  }

  return response.json();
}

// Authenticate an existing user
export async function login(credentials: Credentials): Promise<User> {
  const response = await fetch("/api/auth/login", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(credentials),
  });

  if (response.status === 401) {
    throw new Error("Invalid email or password");
  }

  if (!response.ok) {
    throw new Error("Unable to log in");
  }

  return response.json();
}

// Check whether the user has an active session
export async function getCurrentUser(): Promise<User | null> {
  const response = await fetch("/api/auth/me");

  if (response.status === 401) {
    return null;
  }

  if (!response.ok) {
    throw new Error("Unable to retrieve account");
  }

  return response.json();
}

// Invalidate the current session
export async function logout(): Promise<void> {
  const response = await fetch("/api/auth/logout", {
    method: "POST",
  });

  if (!response.ok) {
    throw new Error("Unable to log out");
  }
}
