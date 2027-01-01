import { useEffect, useState } from "react";
import AccountsPage from "./features/accounts/AccountsPage";
import AuthPage from "./features/auth/AuthPage";
import { logout, refreshSession } from "./lib/api";

type Session = "loading" | "in" | "out";

export default function App() {
  const [session, setSession] = useState<Session>("loading");
  const [error, setError] = useState("");

  useEffect(() => {
    refreshSession()
      .then((ok) => setSession(ok ? "in" : "out"))
      .catch(() => setSession("out"));
  }, []);

  if (session === "loading") return <p className="p-6">Carregando…</p>;
  if (session === "out") return <AuthPage onLogin={() => setSession("in")} />;

  async function leave() {
    try {
      await logout();
      setError("");
      setSession("out");
    } catch {
      setError("Não foi possível sair. Tente novamente.");
    }
  }

  return (
    <div className="min-h-screen bg-canvas text-navy md:flex">
      <nav className="flex items-center justify-between bg-navy p-4 text-white md:w-56 md:flex-col md:items-stretch md:justify-start md:gap-6">
        <strong className="text-xl">Finance AI</strong>
        <span className="rounded-md bg-white/10 px-3 py-2" aria-current="page">Contas</span>
        <button type="button" onClick={() => void leave()} className="text-left underline md:mt-auto">
          Sair
        </button>
      </nav>
      <main className="flex-1 p-6">
        {error && <p role="alert" className="mb-4 text-expense">{error}</p>}
        <AccountsPage />
      </main>
    </div>
  );
}
