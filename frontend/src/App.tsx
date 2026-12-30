import { useCallback, useEffect, useState } from "react";

type Status = "loading" | "ok" | "error";

const messages: Record<Status, [string, string]> = {
  loading: ["Verificando a conexão…", "text-navy"],
  ok: ["API e banco de dados conectados.", "text-income"],
  error: ["Sem conexão. Confira se o backend e o banco estão rodando.", "text-expense"],
};

export default function App() {
  const [status, setStatus] = useState<Status>("loading");

  const check = useCallback(async () => {
    setStatus("loading");
    try {
      const response = await fetch("/api/health");
      setStatus(response.ok ? "ok" : "error");
    } catch {
      setStatus("error");
    }
  }, []);

  useEffect(() => {
    void check();
  }, [check]);

  const [message, color] = messages[status];

  return (
    <main className="min-h-screen bg-canvas text-navy">
      <header className="bg-navy px-6 py-4 text-xl font-bold text-white">Finance AI</header>
      <section className="mx-auto max-w-xl px-6 py-12">
        <h1 className="text-2xl font-bold">Status do sistema</h1>
        <p role="status" className={`mt-3 ${color}`}>{message}</p>
        <button
          type="button"
          onClick={() => void check()}
          disabled={status === "loading"}
          className="mt-6 rounded-md bg-brand px-4 py-2 font-medium text-white disabled:opacity-50"
        >
          Verificar novamente
        </button>
      </section>
    </main>
  );
}
