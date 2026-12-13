import { useEffect, useState } from "react";

function App() {
  const [status, setStatus] = useState("Connecting...");

  useEffect(() => {
    fetch("/api/health")
      .then((response) => {
        if (!response.ok) {
          throw new Error("Backend unavailable");
        }

        return response.json();
      })
      .then((data) => {
        if (data.status === "ok") {
          setStatus("Backend connected");
        } else {
          setStatus("Backend unavailable");
        }
      })
      .catch(() => {
        setStatus("Backend unavailable");
      });
  }, []);

  return (
    <main>
      <h1>PokeStorage</h1>
      <p>{status}</p>
    </main>
  );
}

export default App;
