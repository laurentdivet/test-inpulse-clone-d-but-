// ============================================================
// 🍣 Délice’Go – Menu du jour (Frontend React + Vite)
// ------------------------------------------------------------
// Affiche le catalogue des produits issus du backend FastAPI.
// Utilise TailwindCSS pour une présentation claire et responsive.
// Intègre le header global (v3.0 sticky + shadow).
// ============================================================

import React, { useEffect, useState } from "react";
import { fetchCatalog } from "./api";
import Header from "./components/Header"; // ✅ Header global responsive
import "./App.css";

export default function App() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // ============================================================
  // 🔄 Chargement du menu depuis le backend FastAPI
  // ============================================================
  const loadMenu = async () => {
    try {
      setLoading(true);
      setError("");

      const data = await fetchCatalog();

      if (!data || !Array.isArray(data) || data.length === 0) {
        setError("⚠️ Aucun plat n’est disponible pour le moment.");
        setItems([]);
      } else {
        console.log("✅ Données reçues :", data);
        setItems(data);
      }
    } catch (err) {
      console.error("❌ Erreur lors du chargement du menu :", err);
      setError("❌ Impossible de charger le menu (API indisponible ?)");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadMenu();
  }, []);

  // ============================================================
  // 🧭 États de chargement / erreur
  // ============================================================
  if (loading) {
    return (
      <>
        <Header />
        <div className="min-h-screen flex flex-col items-center justify-center text-gray-600 pt-24">
          <div className="animate-spin rounded-full h-10 w-10 border-t-2 border-b-2 border-green-600 mb-4"></div>
          <p>Chargement du menu du jour...</p>
        </div>
      </>
    );
  }

  if (error) {
    return (
      <>
        <Header />
        <div className="min-h-screen flex items-center justify-center text-red-600 pt-24">
          {error}
        </div>
      </>
    );
  }

  // ============================================================
  // 🧾 Affichage principal
  // ============================================================
  return (
    <>
    {/* ✅ Header global */}
      <Header />

      <main className="min-h-screen bg-gray-50 py-10 px-4 pt-24">
        <h1 className="text-4xl font-extrabold text-center mb-10 text-green-600">
          🍣 Menu Délice’Go — Fraîcheur du jour
        </h1>

        {items.length === 0 ? (
          <p className="text-center text-gray-500">
            Aucun plat n’est disponible pour le moment.
          </p>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-8 max-w-6xl mx-auto">
            {items.map((item) => (
              <div
                key={item.id}
                className="bg-white border border-gray-200 rounded-2xl shadow hover:shadow-lg transition-transform hover:-translate-y-1 p-6"
              >
                <h2 className="text-xl font-semibold text-green-700 mb-2">
                  {item.name}
                </h2>

                {item.category && (
                  <p className="text-sm text-gray-500 mb-3">{item.category}</p>
                )}

                <p className="text-lg font-bold text-gray-900">
                  {item.selling_price
                    ? Number(item.selling_price).toFixed(2)
                    : "—"}{" "}
                  €
                </p>

                {item.ean && (
                  <p className="text-xs text-gray-400 mt-2">EAN : {item.ean}</p>
                )}
              </div>
            ))}
          </div>
        )}
      </main>
    </>
  );
}
