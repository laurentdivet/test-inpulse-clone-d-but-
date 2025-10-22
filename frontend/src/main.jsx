// ============================================================
// 🚀 Délice’Go Frontend – Point d’entrée principal (Stable v1.1)
// ------------------------------------------------------------
// Initialise React, active React Router pour la navigation,
// charge TailwindCSS globalement et monte <App /> et <OrdersPage>.
// ============================================================

import React from "react";
import ReactDOM from "react-dom/client";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import App from "./App"; // 🍣 Page principale (menu du jour)
import OrdersPage from "./pages/Orders"; // 🧾 Page commandes client
import "./index.css"; // ✅ charge Tailwind + styles globaux

// ============================================================
// 🔧 Vérification de la racine HTML
// ============================================================
const rootElement = document.getElementById("root");

if (!rootElement) {
  console.error("❌ Élément #root introuvable dans index.html !");
} else {
  ReactDOM.createRoot(rootElement).render(
    <React.StrictMode>
      <BrowserRouter>
        <Routes>
          {/* === Pages principales === */}
          <Route path="/" element={<App />} />
          <Route path="/orders" element={<OrdersPage />} />

          {/* === Fallback (404) === */}
          <Route
            path="*"
            element={
              <div className="min-h-screen flex flex-col items-center justify-center text-center text-gray-600 p-8">
                <h1 className="text-5xl font-extrabold text-green-600 mb-4">
                  404
                </h1>
                <p className="text-lg mb-6">
                  Oups ! Cette page n’existe pas encore.
                </p>
                <a
                  href="/"
                  className="text-green-600 hover:text-green-800 font-medium"
                >
                  ⬅️ Retour au menu
                </a>
              </div>
            }
          />
        </Routes>
      </BrowserRouter>
    </React.StrictMode>
  );
}
