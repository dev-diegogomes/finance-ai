import { type FormEvent, useCallback, useEffect, useState } from "react";
import { api } from "../../lib/api";
import { button, errorText, input } from "../../lib/ui";

type Category = { id: number; name: string; kind: "income" | "expense" };

export default function CategoriesPage() {
  const [items, setItems] = useState<Category[]>([]);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const load = useCallback(async () => {
    try {
      setItems(await api<Category[]>("/categories"));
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
    const fields = new FormData(form);
    const data = { name: fields.get("name"), kind: fields.get("kind") };
    void run(async () => {
      await api("/categories", data);
      form.reset();
    });
  }

  return (
    <section className="space-y-6">
      <h1 className="text-2xl font-bold">Categorias</h1>
      {error && <p role="alert" className="text-expense">{error}</p>}
      <form onSubmit={create} className="flex flex-wrap gap-3">
        <input name="name" aria-label="Nome" placeholder="Nome" required maxLength={60} className={input} />
        <select name="kind" aria-label="Tipo" className={input} defaultValue="expense">
          <option value="expense">Despesa</option>
          <option value="income">Receita</option>
        </select>
        <button disabled={busy} className={button}>Adicionar</button>
      </form>
      <ul className="max-w-xl divide-y rounded-xl bg-white shadow">
        {items.map((c) => (
          <li key={c.id} className="flex justify-between gap-3 p-3">
            <span>
              {c.name}{" "}
              <small className={c.kind === "income" ? "text-income" : "text-expense"}>
                {c.kind === "income" ? "Receita" : "Despesa"}
              </small>
            </span>
            <button
              type="button" disabled={busy} className="text-expense underline"
              onClick={() => {
                if (window.confirm(`Excluir "${c.name}"?`)) {
                  void run(() => api(`/categories/${c.id}`, undefined, "DELETE"));
                }
              }}
            >
              Excluir
            </button>
          </li>
        ))}
      </ul>
    </section>
  );
}
