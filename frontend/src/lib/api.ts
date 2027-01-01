let token: string | null = null;
let refreshing: Promise<boolean> | null = null;

async function doRefresh(): Promise<boolean> {
  const response = await fetch("/api/auth/refresh", { method: "POST" });
  token = response.ok ? (await response.json()).access_token : null;
  return response.ok;
}

/** Uma renovação por vez, inclusive entre abas: o refresh token só vale uma vez. */
export function refreshSession(): Promise<boolean> {
  refreshing ??= (async () => {
    try {
      // "await" desfaz a Promise aninhada que o tipo de locks.request declara.
      return await navigator.locks.request("finance-ai-refresh", doRefresh);
    } finally {
      refreshing = null;
    }
  })();
  return refreshing;
}

export class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message);
  }
}

export async function api<T>(
  path: string,
  body?: unknown,
  method = body === undefined ? "GET" : "POST",
  retry = true,
): Promise<T> {
  const headers: Record<string, string> = {};
  if (token) headers.Authorization = `Bearer ${token}`;
  if (body !== undefined) headers["Content-Type"] = "application/json";

  const response = await fetch(`/api${path}`, {
    method,
    headers,
    body: body === undefined ? undefined : JSON.stringify(body),
  });

  if (response.status === 401 && retry && token && (await refreshSession())) {
    return api<T>(path, body, method, false);
  }
  if (!response.ok) {
    const data = await response.json().catch(() => null);
    const message =
      typeof data?.detail === "string" ? data.detail : "Confira os dados informados.";
    throw new ApiError(response.status, message);
  }
  if (response.status === 204) return undefined as T;
  return response.json();
}

export async function login(email: string, password: string): Promise<void> {
  const data = await api<{ access_token: string }>("/auth/login", { email, password });
  token = data.access_token;
}

export async function logout(): Promise<void> {
  const response = await fetch("/api/auth/logout", { method: "POST" });
  if (!response.ok) throw new ApiError(response.status, "Não foi possível sair.");
  token = null;
}
