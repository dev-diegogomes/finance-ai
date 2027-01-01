export const input = "rounded-md border border-slate-300 bg-white px-3 py-2";
export const button = "rounded-md bg-brand px-4 py-2 font-medium text-white disabled:opacity-50";
export const money = new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" });

export function errorText(error: unknown): string {
  return error instanceof Error ? error.message : "Erro inesperado.";
}
