/* =========================================================
   🌐 Délice’Go Frontend API Helper (v2.1 Stable ✅)
   ---------------------------------------------------------
   Centralise tous les appels REST vers le backend FastAPI :
   - Catalogue produits / menu-items
   - Panier (réservation / libération)
   - Commandes (checkout)
   - Historique client
   - CRUD admin pour les plats
   ========================================================= */

const API_BASE =
  import.meta.env.VITE_API_URL?.replace(/\/+$/, "") || "http://127.0.0.1:8000";

/* =========================================================
   ⚙️ Fonctions utilitaires génériques
   ========================================================= */

/**
 * Exécute une requête GET JSON standardisée.
 */
async function getJSON(endpoint) {
  const url = `${API_BASE}${endpoint}`;
  try {
    const res = await fetch(url);
    if (!res.ok) throw new Error(`Erreur ${res.status} (${res.statusText})`);
    return await res.json();
  } catch (err) {
    console.error(`❌ [GET] ${url}\n→ ${err.message}`);
    return null;
  }
}

/**
 * Exécute une requête POST / PUT / DELETE JSON standardisée.
 */
async function sendJSON(endpoint, method = "POST", body = {}) {
  const url = `${API_BASE}${endpoint}`;
  try {
    const res = await fetch(url, {
      method,
      headers: { "Content-Type": "application/json" },
      body: Object.keys(body).length ? JSON.stringify(body) : undefined,
    });

    if (!res.ok) {
      const text = await res.text();
      throw new Error(text || `Erreur ${res.status} (${res.statusText})`);
    }

    // certaines routes 204 (DELETE) n'ont pas de JSON
    return (await res.text()) ? await res.json() : {};
  } catch (err) {
    console.error(`❌ [${method}] ${url}\n→ ${err.message}`);
    return { error: err.message };
  }
}

/* =========================================================
   🛒 API – Délice’Go Public / Client
   ========================================================= */

/**
 * 🔹 Récupère la liste des plats disponibles (MenuItem)
 */
export async function fetchCatalog(query = "") {
  const q = query ? `?q=${encodeURIComponent(query)}` : "";
  const data = await getJSON(`/api/menu-items${q}`); // ✅ corrigé (pas de double /)
  return Array.isArray(data) ? data : [];
}

/**
 * 🔸 Réserve un article dans le panier (simulé localement)
 */
export async function reserve(itemId, qty = 1) {
  console.log(`🛍️ Réservation locale de ${qty} unité(s) pour l’article #${itemId}`);
  return { ok: true, itemId, qty };
}

/**
 * 🔸 Libère un article réservé
 */
export async function release(itemId, qty = 1) {
  console.log(`🔄 Libération locale de ${qty} unité(s) pour l’article #${itemId}`);
  return { ok: true, itemId, qty };
}

/**
 * ✅ Valide une commande (checkout)
 */
export async function checkout(storeId, items, customerId = null, userId = null) {
  return sendJSON("/api/orders/checkout", "POST", {
    store_id: storeId,
    items,
    customer_id: customerId,
    user_id: userId,
  });
}

/**
 * 📜 Récupère les commandes d’un client
 */
export async function getOrders(customerId = 1) {
  const data = await getJSON(`/api/customers/${customerId}/orders`);
  return Array.isArray(data) ? data : [];
}

/* =========================================================
   🧰 Fonctions Admin (CRUD MenuItem)
   ========================================================= */

/**
 * 🟢 Crée un nouveau plat
 */
export async function createMenuItem(payload) {
  return sendJSON("/api/menu-items/", "POST", payload);
}

/**
 * 🟡 Met à jour un plat existant
 */
export async function updateMenuItem(id, payload) {
  return sendJSON(`/api/menu-items/${id}`, "PUT", payload);
}

/**
 * 🔴 Supprime un plat
 */
export async function deleteMenuItem(id) {
  return sendJSON(`/api/menu-items/${id}`, "DELETE");
}

/* =========================================================
   🔍 Debug helper
   ========================================================= */
export function logAPI() {
  console.log("🌍 API_BASE =", API_BASE);
}
