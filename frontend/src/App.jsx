// ============================================================
// 🍣 Délice’Go – Menu du jour (Frontend React + Vite)
// ------------------------------------------------------------
// Récupère les produits depuis le backend FastAPI
// et les affiche dans une grille stylée TailwindCSS.
// Intègre le header global responsive (v3.0 sticky + shadow).
// ============================================================

import React, { useEffect, useState } from "react";
import { fetchCatalog } from "./api";
import Header from "./components/Header"; // ✅ Header responsive/sticky
import "./App.css";

export default function App() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // ============================================================
  // 🔄 Chargement du menu depuis l’API
  // ============================================================
  const loadMenu = async () => {
    setLoading(true);
    setError("");
    try {
      const data = await fetchCatalog();
      if (Array.isArray(data) && data.length > 0) {
        console.log("✅ Données reçues :", data);
        setItems(data);
      } else {
        setError("⚠️ Aucun plat n’est disponible pour le moment.");
      }
    } catch (err) {
      console.error("❌ Erreur chargement menu :", err);
      setError("❌ Impossible de charger le menu (backend éteint ?)");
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
  if (loading)
    return (
      <>
        <Header />
        <div className="min-h-screen flex items-center justify-center text-gray-600 pt-24">
          ⏳ Chargement du menu du jour...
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
          🍣 Menu Délice’Go – Fraîcheur du jour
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
                <p className="text-sm text-gray-500 mb-3">{item.category}</p>
                <p className="text-lg font-bold text-gray-900">
                  {Number(item.selling_price).toFixed(2)} €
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
