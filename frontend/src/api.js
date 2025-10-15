/* =========================================================
   🌐 DeliceGo Frontend API Helper
   ---------------------------------------------------------
   Centralise les appels à l’API FastAPI du backend DeliceGo.
   Gère :
   - catalogue des produits (menus)
   - panier : réservation / libération
   - commande : validation (checkout)
   - historique des commandes client
   ========================================================= */

const API_BASE = import.meta.env.VITE_API_URL || "/api";

/**
 * Requête générique GET
 */
async function getJSON(url) {
  try {
    const res = await fetch(url);
    if (!res.ok) throw new Error(`Erreur ${res.status}`);
    return await res.json();
  } catch (err) {
    console.error("Erreur GET", url, err);
    return null;
  }
}

/**
 * Requête générique POST
 */
async function postJSON(url, body) {
  try {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    if (!res.ok) {
      const text = await res.text();
      throw new Error(text || `Erreur ${res.status}`);
    }
    return await res.json();
  } catch (err) {
    console.error("Erreur POST", url, err);
    return { error: err.message };
  }
}

/* =========================================================
   🛒 API DELICEGO
   ========================================================= */

/**
 * 🔹 Catalogue des produits disponibles pour un store
 */
export async function fetchCatalog(storeId = 1) {
  const data = await getJSON(`${API_BASE}/v1/dashboard/products?store_id=${storeId}`);
  return Array.isArray(data) ? data : [];
}

/**
 * 🔸 Réserve un article dans le panier (côté serveur)
 */
export async function reserve(item_id, qty) {
  return postJSON(`${API_BASE}/v1/cart/reserve`, { item_id, qty });
}

/**
 * 🔸 Libère un article réservé
 */
export async function release(item_id, qty) {
  return postJSON(`${API_BASE}/v1/cart/release`, { item_id, qty });
}

/**
 * ✅ Valide une commande (checkout)
 */
export async function checkout(store_id, items, customer_id = null, user_id = null) {
  return postJSON(`${API_BASE}/v1/orders/checkout`, {
    store_id,
    items,
    customer_id,
    user_id,
  });
}

/**
 * 📜 Récupère les commandes d’un client
 */
export async function getOrders(customer_id = 1) {
  const data = await getJSON(`${API_BASE}/v1/customers/${customer_id}/orders`);
  return Array.isArray(data) ? data : [];
}
