import React, { useEffect, useState } from "react";
import { fetchCatalog, reserve } from "../api";

export default function Catalog() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [storeId] = useState(1); // 🔹 Id du magasin courant (modifiable selon utilisateur)

  useEffect(() => {
    async function load() {
      try {
        setLoading(true);
        const data = await fetchCatalog(storeId);
        setItems(Array.isArray(data) ? data : []);
      } catch (err) {
        console.error("Erreur chargement catalogue :", err);
        setError("Impossible de charger le catalogue");
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [storeId]);

  async function handleReserve(it) {
    const res = await reserve(it.inventory_item_id || it.id, 1);
    if (res?.error) {
      alert(`❌ Erreur : ${res.error}`);
    } else {
      alert(`✅ Réservé 1x ${it.name}`);
    }
  }

  if (loading)
    return (
      <div className="p-6 text-center text-gray-500">
        Chargement du catalogue...
      </div>
    );

  if (error)
    return (
      <div className="p-6 text-center text-red-600">
        {error}
      </div>
    );

  if (!items.length)
    return (
      <div className="p-6 text-center text-gray-500">
        Aucun produit disponible pour le moment.
      </div>
    );

  return (
    <div className="p-6 max-w-5xl mx-auto">
      <h1 className="text-2xl font-bold mb-6 text-gray-800">
        🍱 Catalogue DeliceGo
      </h1>
      <ul className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {items.map((it) => (
          <li
            key={it.id}
            className="bg-white rounded-lg shadow p-4 flex flex-col justify-between"
          >
            <div>
              <h2 className="text-lg font-semibold text-gray-700 mb-2">
                {it.name}
              </h2>
              {it.category && (
                <p className="text-sm text-gray-500 mb-2">
                  {it.category}
                </p>
              )}
              {it.selling_price && (
                <p className="font-medium text-gray-800 mb-4">
                  {it.selling_price.toFixed(2)} €
                </p>
              )}
            </div>
            <button
              onClick={() => handleReserve(it)}
              className="mt-auto bg-blue-600 text-white py-2 px-4 rounded hover:bg-blue-700 transition"
            >
              Ajouter au panier
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
}
