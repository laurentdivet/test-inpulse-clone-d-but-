const API_URL = "http://localhost:5000/api"; // ⚠️ Adapter quand tu déploies

// --- Dashboard ---
export async function fetchDashboard({ granularity = "day", start_date, end_date } = {}) {
  let url = `${API_URL}/dashboard?granularity=${granularity}`;
  if (start_date) url += `&start_date=${start_date}`;
  if (end_date) url += `&end_date=${end_date}`;
  const res = await fetch(url);
  return res.json();
}

// --- Forecast ---
export async function fetchForecast(days = 7) {
  const res = await fetch(`${API_URL}/forecast?days=${days}`);
  return res.json();
}

// --- Orders ---
export async function getOrders() {
  const res = await fetch(`${API_URL}/orders`);
  return res.json();
}

export async function createOrder(order) {
  const res = await fetch(`${API_URL}/orders`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(order),
  });
  return res.json();
}

export async function updateOrder(id, order) {
  const res = await fetch(`${API_URL}/orders/${id}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(order),
  });
  return res.json();
}

export async function deleteOrder(id) {
  const res = await fetch(`${API_URL}/orders/${id}`, { method: "DELETE" });
  return res.json();
}

// --- Inventory ---
export async function getInventory() {
  const res = await fetch(`${API_URL}/inventory`);
  return res.json();
}

export async function updateInventory(id, item) {
  const res = await fetch(`${API_URL}/inventory/${id}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(item),
  });
  return res.json();
}

// --- Export Excel par email ---
export async function exportEmail({ start_date, end_date } = {}) {
  const res = await fetch(`${API_URL}/export-email`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ start_date, end_date }),
  });
  return res.json();
}
