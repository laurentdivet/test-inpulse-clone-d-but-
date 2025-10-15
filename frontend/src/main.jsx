import React from "react";
import { createRoot } from "react-dom/client";
import {
  BrowserRouter,
  Routes,
  Route,
  NavLink,
  Navigate,
} from "react-router-dom";
import "./index.css";

// Pages principales
import Catalog from "./pages/Catalog.jsx";
import Cart from "./pages/Cart.jsx";
import Checkout from "./pages/Checkout.jsx";
import Orders from "./pages/Orders.jsx";
import Dashboard from "./pages/Dashboard.jsx";

/* =========================================================
   🌐 Application DeliceGo
   ---------------------------------------------------------
   - Routage principal (client + gestion)
   - Barre de navigation réactive
   - Fallback 404 propre
   ========================================================= */
function App() {
  const navLinkClasses = ({ isActive }) =>
    `px-3 py-1 rounded transition ${
      isActive
        ? "bg-blue-600 text-white shadow-sm"
        : "text-gray-700 hover:text-blue-600"
    }`;

  return (
    <BrowserRouter>
      {/* Barre de navigation */}
      <header className="bg-white shadow-sm">
        <nav className="flex flex-wrap items-center justify-between max-w-6xl mx-auto px-4 py-3 gap-3">
          <h1 className="text-xl font-bold text-blue-700">DeliceGo</h1>
          <div className="flex flex-wrap gap-2">
            <NavLink to="/" className={navLinkClasses} end>
              Catalogue
            </NavLink>
            <NavLink to="/cart" className={navLinkClasses}>
              Panier
            </NavLink>
            <NavLink to="/orders" className={navLinkClasses}>
              Mes commandes
            </NavLink>
            <NavLink to="/dashboard" className={navLinkClasses}>
              Gestion
            </NavLink>
          </div>
        </nav>
      </header>

      {/* Contenu principal */}
      <main className="min-h-[calc(100vh-4rem)] bg-gray-50">
        <Routes>
          <Route path="/" element={<Catalog />} />
          <Route path="/cart" element={<Cart />} />
          <Route path="/checkout" element={<Checkout />} />
          <Route path="/orders" element={<Orders />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/home" element={<Navigate to="/" replace />} />
          {/* Page 404 */}
          <Route
            path="*"
            element={
              <div className="flex flex-col items-center justify-center h-[70vh] text-center">
                <h2 className="text-3xl font-semibold text-gray-700 mb-2">
                  Page introuvable
                </h2>
                <p className="text-gray-500 mb-4">
                  La page que vous recherchez n’existe pas.
                </p>
                <NavLink
                  to="/"
                  className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700"
                >
                  Retour à l’accueil
                </NavLink>
              </div>
            }
          />
        </Routes>
      </main>

      {/* Pied de page simple */}
      <footer className="bg-white border-t text-center py-3 text-sm text-gray-500">
        © {new Date().getFullYear()} DeliceGo · Tous droits réservés
      </footer>
    </BrowserRouter>
  );
}

// Point d’entrée React
const root = document.getElementById("root");
createRoot(root).render(<App />);
