// ============================================================
// 🧾 Délice’Go – Page Commandes Client (Frontend React + Vite)
// ------------------------------------------------------------
// Affiche la liste des commandes passées par un client.
// Données récupérées depuis FastAPI (/api/customers/{id}/orders).
// Intègre le header global sticky responsive.
// ============================================================

import React, { useEffect, useState } from "react";
import Header from "../components/Header";
import { getOrders } from "../api";

export default function OrdersPage() {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const CUSTOMER_ID = 1; // 🔧 à remplacer plus tard par session / authentification

  // ============================================================
  // 🔄 Chargement des commandes depuis l’API
  // ============================================================
  const loadOrders = async () => {
    setLoading(true);
    setError("");
    try {
      const data = await getOrders(CUSTOMER_ID);
      console.log("✅ Commandes reçues :", data);
      if (Array.isArray(data) && data.length > 0) {
        setOrders(data);
      } else {
        setError("Aucune commande n’a encore été passée.");
      }
    } catch (err) {
      console.error("❌ Erreur chargement commandes :", err);
      setError("Impossible de récupérer vos commandes.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadOrders();
  }, []);

  // ============================================================
  // 🧭 États de chargement / erreur
  // ============================================================
  if (loading)
    return (
      <>
        <Header />
        <div className="min-h-screen flex items-center justify-center text-gray-600 pt-24">
          ⏳ Chargement de vos commandes...
        </div>
      </>
    );

  if (error)
    return (
      <>
        <Header />
        <div className="min-h-screen flex items-center justify-center text-red-600 pt-24">
          {error}
        </div>
      </>
    );

  // ============================================================
  // 🧾 Affichage principal
  // ============================================================
  return (
    <>
      <Header />
      <main className="min-h-screen bg-gray-50 py-10 px-4 pt-24">
        <h1 className="text-4xl font-extrabold text-center mb-10 text-green-600">
          🧾 Mes Commandes
        </h1>

        <div className="max-w-4xl mx-auto space-y-6">
          {orders.map((order) => (
            <div
              key={order.id}
              className="bg-white border border-gray-200 rounded-2xl shadow hover:shadow-lg transition p-6"
            >
              <div className="flex justify-between items-center mb-4">
                <h2 className="text-xl font-semibold text-green-700">
                  Commande #{order.id}
                </h2>
                <span
                  className={`px-3 py-1 rounded-full text-sm font-medium ${
                    order.status === "completed"
                      ? "bg-green-100 text-green-700"
                      : order.status === "pending"
                      ? "bg-yellow-100 text-yellow-700"
                      : "bg-gray-100 text-gray-600"
                  }`}
                >
                  {order.status || "en attente"}
                </span>
              </div>

              <p className="text-sm text-gray-500 mb-2">
                🗓️ Date :{" "}
                {new Date(order.date || order.created_at).toLocaleDateString()}
              </p>
              <p className="text-sm text-gray-500 mb-4">
                🏪 Magasin : {order.store_name || "Inconnu"}
              </p>

              {order.items && order.items.length > 0 && (
                <ul className="divide-y divide-gray-100 mb-4">
                  {order.items.map((item, idx) => (
                    <li key={idx} className="py-2 flex justify-between">
                      <span className="text-gray-700">
                        {item.name} × {item.quantity}
                      </span>
                      <span className="text-gray-900 font-semibold">
                        {(item.price * item.quantity).toFixed(2)} €
                      </span>
                    </li>
                  ))}
                </ul>
              )}

              <div className="flex justify-between items-center border-t border-gray-100 pt-4">
                <span className="text-gray-500">💳 Total :</span>
                <span className="text-lg font-bold text-gray-900">
                  {Number(order.total || 0).toFixed(2)} €
                </span>
              </div>
            </div>
          ))}
        </div>
      </main>
    </>
  );
}
