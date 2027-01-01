import { type FormEvent, useCallback, useEffect, useState } from "react";
import { api } from "../../lib/api";
import { button, errorText, input, money } from "../../lib/ui";

type Kind = "income" | "expense";
type Account = { id: number; name: string };
type Category = { id: number; name: string; kind: Kind };
type Transaction = {
  id: number; kind: Kind; description: string; amount: string;
  date: string; account_id: number; category_id: number | null;
};

const today = () => new Date().toLocaleDateString("en-CA"); // AAAA-MM-DD local
const brDate = (value: string) => value.split("-").reverse().join("/");

export default function TransactionsPage() {
  const [items, setItems] = useState<Transaction[]>([]);
  const [accounts, setAccounts] = useState<Account[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [kind, setKind] = useState<Kind>("expense");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const load = useCallback(async () => {
    try {
      const [t, a, c] = await Promise.all([
        api<Transaction[]>("/transactions"),
        api<Account[]>("/accounts"),
        api<Category[]>("/categories"),
      ]);
      setItems(t);
      setAccounts(a);
      setCategories(c);
    } catch (err) {
      setError(errorText(err));
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  async function run(action: () => Promise<unknown>) {
    setBusy(true);
    setError("");
    try {
      await action();
      await load();
    } catch (err) {
      setError(errorText(err));
    } finally {
      setBusy(false);
    }
  }

  function create(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const data = new FormData(form);
    void run(async () => {
      await api("/transactions", {
        kind,
        description: data.get("description"),
        amount: data.get("amount"),
        date: data.get("date"),
        account_id: Number(data.get("account")),
        category_id: Number(data.get("category")) || null,
      });
      form.reset();
    });
  }

  return (
    <section className="space-y-6">
      <h1 className="text-2xl font-bold">Lançamentos</h1>
      {error && <p role="alert" className="text-expense">{error}</p>}
      {accounts.length === 0 && <p>Cadastre uma conta antes de fazer lançamentos.</p>}
      <form onSubmit={create} className="flex flex-wrap gap-3">
        <select aria-label="Tipo" className={input} value={kind} onChange={(e) => setKind(e.target.value as Kind)}>
          <option value="expense">Despesa</option>
          <option value="income">Receita</option>
        </select>
        <input name="description" aria-label="Descrição" placeholder="Descrição" required maxLength={160} className={input} />
        <input name="amount" aria-label="Valor" placeholder="Valor" type="number" min="0.01" step="0.01" required className={input} />
        <input name="date" aria-label="Data" type="date" required defaultValue={today()} className={input} />
        <select name="account" aria-label="Conta" required className={input}>
          {accounts.map((a) => <option key={a.id} value={a.id}>{a.name}</option>)}
        </select>
        <select name="category" aria-label="Categoria" className={input}>
          <option value="">Sem categoria</option>
          {categories.filter((c) => c.kind === kind).map((c) => (
            <option key={c.id} value={c.id}>{c.name}</option>
          ))}
        </select>
        <button disabled={busy || accounts.length === 0} className={button}>Adicionar</button>
      </form>
      <p className="text-sm">Mostrando os 50 lançamentos mais recentes.</p>
      <ul className="divide-y rounded-xl bg-white shadow">
        {items.map((t) => (
          <li key={t.id} className="flex flex-wrap items-center justify-between gap-3 p-3">
            <span>
              {brDate(t.date)} · {t.description}
              <small className="block">
                {accounts.find((a) => a.id === t.account_id)?.name}
                {" · "}
                {categories.find((c) => c.id === t.category_id)?.name ?? "Sem categoria"}
              </small>
            </span>
            <span className="flex gap-4">
              <strong className={t.kind === "income" ? "text-income" : "text-expense"}>
                {t.kind === "income" ? "+" : "−"} {money.format(Number(t.amount))}
              </strong>
              <button
                type="button" disabled={busy} className="text-expense underline"
                onClick={() => {
                  if (window.confirm(`Excluir "${t.description}"?`)) {
                    void run(() => api(`/transactions/${t.id}`, undefined, "DELETE"));
                  }
                }}
              >
                Excluir
              </button>
            </span>
          </li>
        ))}
      </ul>
    </section>
  );
}
