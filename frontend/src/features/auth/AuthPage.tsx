import { type FormEvent, useState } from "react";
import { api, login } from "../../lib/api";

const input = "mt-1 w-full rounded-md border border-slate-300 bg-white px-3 py-2";

export default function AuthPage({ onLogin }: { onLogin: () => void }) {
  const [creating, setCreating] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const data = new FormData(event.currentTarget);
    const email = String(data.get("email"));
    const password = String(data.get("password"));
    setBusy(true);
    setError("");
    try {
      if (creating) {
        await api("/auth/register", { name: data.get("name"), email, password });
      }
      await login(email, password);
      onLogin();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Erro inesperado.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="flex min-h-screen items-center justify-center bg-canvas p-4 text-navy">
      <form onSubmit={submit} className="w-full max-w-sm space-y-4 rounded-xl bg-white p-6 shadow">
        <h1 className="text-2xl font-bold">Finance AI</h1>
        <p>{creating ? "Crie sua conta" : "Entre na sua conta"}</p>
        {creating && (
          <label className="block">
            Nome
            <input name="name" required minLength={2} maxLength={120} className={input} />
          </label>
        )}
        <label className="block">
          E-mail
          <input name="email" type="email" required autoComplete="email" className={input} />
        </label>
        <label className="block">
          Senha
          <input
            name="password" type="password" required maxLength={128}
            minLength={creating ? 8 : undefined}
            autoComplete={creating ? "new-password" : "current-password"}
            className={input}
          />
        </label>
        {error && <p role="alert" className="text-expense">{error}</p>}
        <button disabled={busy} className="w-full rounded-md bg-brand py-2 font-medium text-white disabled:opacity-50">
          {busy ? "Aguarde…" : creating ? "Cadastrar" : "Entrar"}
        </button>
        <button
          type="button" className="w-full text-sm text-brand underline"
          onClick={() => { setCreating(!creating); setError(""); }}
        >
          {creating ? "Já tenho conta" : "Criar uma conta"}
        </button>
      </form>
    </main>
  );
}
