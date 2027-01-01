import { type FormEvent, useCallback, useEffect, useState } from "react";
import { api } from "../../lib/api";

type Balance = { account_id: number; name: string; balance: string };

const money = new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" });
const color = (value: number) => (value < 0 ? "text-expense" : "text-income");

export default function AccountsPage() {
  const [accounts, setAccounts] = useState<Balance[] | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const load = useCallback(async () => {
    try {
      setAccounts(await api<Balance[]>("/balances"));
      setError("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Erro ao carregar.");
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  async function create(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const data = new FormData(form);
    setBusy(true);
    try {
      await api("/accounts", {
        name: data.get("name"),
        initial_balance: data.get("initial") || "0",
      });
      form.reset();
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Erro ao salvar.");
    } finally {
      setBusy(false);
    }
  }

  // Soma em centavos para não acumular erro de arredondamento.
  const total = (accounts ?? []).reduce((sum, a) => sum + Math.round(Number(a.balance) * 100), 0) / 100;
  const input = "rounded-md border border-slate-300 bg-white px-3 py-2";

  return (
    <section className="space-y-6">
      <h1 className="text-2xl font-bold">Contas</h1>
      {error && <p role="alert" className="text-expense">{error}</p>}
      {accounts === null ? (
        !error && <p>Carregando…</p>
      ) : (
        <>
          <p>
            Saldo total: <strong className={`text-2xl ${color(total)}`}>{money.format(total)}</strong>
          </p>
          {accounts.length === 0 && <p>Nenhuma conta ainda. Cadastre a primeira abaixo.</p>}
          <ul className="grid gap-3 sm:grid-cols-2">
            {accounts.map((a) => (
              <li key={a.account_id} className="rounded-xl bg-white p-4 shadow">
                <p>{a.name}</p>
                <p className={`text-xl font-bold ${color(Number(a.balance))}`}>
                  {money.format(Number(a.balance))}
                </p>
              </li>
            ))}
          </ul>
        </>
      )}
      <form onSubmit={create} className="flex flex-wrap items-end gap-3">
        <label className="flex flex-col">
          Nome da conta
          <input name="name" required maxLength={80} className={input} />
        </label>
        <label className="flex flex-col">
          Saldo inicial (R$)
          <input name="initial" type="number" step="0.01" className={input} />
        </label>
        <button disabled={busy} className="rounded-md bg-brand px-4 py-2 font-medium text-white disabled:opacity-50">
          Adicionar conta
        </button>
      </form>
    </section>
  );
}
