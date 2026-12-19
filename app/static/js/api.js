// 백엔드 REST API 호출 모듈 (fetch 래퍼)

async function request(url, options = {}) {
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (res.status === 204) return null;
  const body = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(body.error || `요청 실패 (${res.status})`);
  return body;
}

export const api = {
  categories: () => request("/api/categories"),

  listTransactions: (params) =>
    request(`/api/transactions?${new URLSearchParams(params)}`),
  createTransaction: (data) =>
    request("/api/transactions", { method: "POST", body: JSON.stringify(data) }),
  updateTransaction: (id, data) =>
    request(`/api/transactions/${id}`, { method: "PUT", body: JSON.stringify(data) }),
  deleteTransaction: (id) =>
    request(`/api/transactions/${id}`, { method: "DELETE" }),
  exportUrl: (params) => `/api/transactions/export.csv?${new URLSearchParams(params)}`,

  saveBudget: (data) =>
    request("/api/budgets", { method: "PUT", body: JSON.stringify(data) }),

  stats: (month) => request(`/api/stats?month=${month}`),
};
