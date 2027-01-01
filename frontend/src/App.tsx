import { useEffect, useState } from "react";
import AccountsPage from "./features/accounts/AccountsPage";
import AuthPage from "./features/auth/AuthPage";
import CategoriesPage from "./features/categories/CategoriesPage";
import DashboardPage from "./features/dashboard/DashboardPage";
import TransactionsPage from "./features/transactions/TransactionsPage";
import { logout, refreshSession } from "./lib/api";

type Session = "loading" | "in" | "out";

const pages = {
  Painel: DashboardPage,
  Contas: AccountsPage,
  Lançamentos: TransactionsPage,
  Categorias: CategoriesPage,
};
type PageName = keyof typeof pages;

export default function App() {
  const [session, setSession] = useState<Session>("loading");
  const [page, setPage] = useState<PageName>("Painel");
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
      setPage("Painel");
      setSession("out");
    } catch {
      setError("Não foi possível sair. Tente novamente.");
    }
  }

  const Page = pages[page];

  return (
    <div className="min-h-screen bg-canvas text-navy md:flex">
      <nav className="flex flex-wrap items-center gap-3 bg-navy p-4 text-white md:w-56 md:flex-col md:items-stretch">
        <strong className="text-xl">Finance AI</strong>
        {(Object.keys(pages) as PageName[]).map((name) => (
          <button
            key={name} type="button" onClick={() => setPage(name)}
            aria-current={name === page ? "page" : undefined}
            className={`rounded-md px-3 py-2 text-left ${name === page ? "bg-white/15" : ""}`}
          >
            {name}
          </button>
        ))}
        <button type="button" onClick={() => void leave()} className="text-left underline md:mt-auto">
          Sair
        </button>
      </nav>
      <main className="flex-1 p-6">
        {error && <p role="alert" className="mb-4 text-expense">{error}</p>}
        <Page />
      </main>
    </div>
  );
}
