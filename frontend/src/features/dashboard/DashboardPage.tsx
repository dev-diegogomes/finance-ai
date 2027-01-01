import { useEffect, useState } from "react";
import {
  Bar, BarChart, Cell, Legend, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";
import { api } from "../../lib/api";
import { errorText, input, money } from "../../lib/ui";

type Summary = {
  income: string; expense: string; result: string; total_balance: string;
  months: { month: string; income: string; expense: string }[];
  categories: { name: string; total: string }[];
};

const COLORS = ["#2563EB", "#14213D", "#16A34A", "#DC2626", "#D97706", "#7C3AED", "#0891B2"];
const format = (value: unknown) => money.format(Number(value));
const currentMonth = () => new Date().toLocaleDateString("en-CA").slice(0, 7);

export default function DashboardPage() {
  const [month, setMonth] = useState(currentMonth);
  const [data, setData] = useState<Summary | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true; // ignora respostas de um mês já trocado
    setData(null);
    setError("");
    api<Summary>(`/reports/summary?month=${month}`)
      .then((result) => { if (active) setData(result); })
      .catch((err) => { if (active) setError(errorText(err)); });
    return () => { active = false; };
  }, [month]);

  const cards = data && [
    ["Saldo atual", data.total_balance],
    ["Receitas do mês", data.income],
    ["Despesas do mês", data.expense],
    [Number(data.result) < 0 ? "Prejuízo do mês" : "Lucro do mês", data.result],
  ];
  const income = Number(data?.income ?? 0);

  return (
    <section className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-2xl font-bold">Painel</h1>
        <input
          type="month" aria-label="Mês" className={input} value={month}
          onChange={(e) => e.target.value && setMonth(e.target.value)}
        />
      </div>
      {error && <p role="alert" className="text-expense">{error}</p>}
      {!data && !error && <p>Carregando…</p>}
      {data && cards && (
        <>
          <ul className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
            {cards.map(([label, value]) => (
              <li key={label} className="rounded-xl bg-white p-4 shadow">
                <p>{label}</p>
                <p className="text-xl font-bold">{format(value)}</p>
              </li>
            ))}
          </ul>
          {income > 0 && (
            <p>
              Taxa de economia no mês: <strong>{((Number(data.result) / income) * 100).toFixed(1).replace(".", ",")}%</strong>
            </p>
          )}
          <div className="rounded-xl bg-white p-4 shadow">
            <h2 className="mb-3 font-bold">Últimos 6 meses</h2>
            <ResponsiveContainer width="100%" height={280}>
              <BarChart
                data={data.months.map((m) => ({
                  name: `${m.month.slice(5, 7)}/${m.month.slice(2, 4)}`,
                  Receitas: Number(m.income),
                  Despesas: Number(m.expense),
                }))}
              >
                <XAxis dataKey="name" />
                <YAxis width={70} />
                <Tooltip formatter={format} />
                <Legend />
                <Bar dataKey="Receitas" fill="#16A34A" />
                <Bar dataKey="Despesas" fill="#DC2626" />
              </BarChart>
            </ResponsiveContainer>
          </div>
          <div className="rounded-xl bg-white p-4 shadow">
            <h2 className="mb-3 font-bold">Despesas por categoria</h2>
            {data.categories.length === 0 ? (
              <p>Nenhuma despesa neste mês.</p>
            ) : (
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={data.categories.map((c) => ({ name: c.name, value: Number(c.total) }))}
                    dataKey="value" nameKey="name" outerRadius={100}
                  >
                    {data.categories.map((c, i) => <Cell key={c.name} fill={COLORS[i % COLORS.length]} />)}
                  </Pie>
                  <Tooltip formatter={format} />
                  <Legend />
                </PieChart>
              </ResponsiveContainer>
            )}
          </div>
        </>
      )}
    </section>
  );
}
