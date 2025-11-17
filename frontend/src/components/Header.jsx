// ============================================================
// 🍱 Délice’Go – Header Deluxe Responsive (v3.2 Auth + UX ✅)
// ------------------------------------------------------------
// ✅ Design 100% responsive (desktop + mobile burger)
// ✅ Logo Délice’Go sticky + ombre dynamique au scroll
// ✅ Détection automatique de connexion (token FastAPI)
// ✅ Liens : Menu / Commandes / Tableau de bord / Compte client
// ============================================================

import React, { useState, useEffect } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Menu, X } from "lucide-react";
import { isLoggedIn, logoutUser } from "../api/auth"; // ⚙️ API Auth

export default function Header() {
  const [menuOpen, setMenuOpen] = useState(false);
  const [scrolled, setScrolled] = useState(false);
  const [loggedIn, setLoggedIn] = useState(false);
  const navigate = useNavigate();

  // === Effet d’ombre lors du scroll ===
  useEffect(() => {
    const handleScroll = () => setScrolled(window.scrollY > 10);
    window.addEventListener("scroll", handleScroll);
    return () => window.removeEventListener("scroll", handleScroll);
  }, []);

  // === Vérifie l’état de connexion au chargement ===
  useEffect(() => {
    setLoggedIn(isLoggedIn());
  }, []);

  const toggleMenu = () => setMenuOpen(!menuOpen);
  const closeMenu = () => setMenuOpen(false);

  const handleLogout = () => {
    logoutUser();
    setLoggedIn(false);
    navigate("/login");
  };

  return (
    <header
      className={`fixed top-0 left-0 w-full z-50 transition-all duration-300 ${
        scrolled
          ? "bg-white/90 backdrop-blur-sm shadow-md border-b border-gray-200"
          : "bg-white border-b border-transparent"
      }`}
    >
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        {/* === Logo === */}
        <Link
          to="/"
          className="flex items-center space-x-2 hover:opacity-90 transition"
        >
          <img
            src="/logo-delicego.svg"
            alt="Délice’Go"
            className="h-10 w-auto"
          />
          <span className="text-2xl font-bold text-green-600 tracking-tight">
            Délice’Go
          </span>
        </Link>

        {/* === Navigation Desktop === */}
        <nav className="hidden md:flex items-center space-x-8">
          <Link
            to="/"
            className="text-gray-700 hover:text-green-600 font-medium transition"
          >
            🍣 Menu
          </Link>

          <Link
            to="/orders"
            className="text-gray-700 hover:text-green-600 font-medium transition"
          >
            🧾 Commandes
          </Link>

          <a
            href="http://127.0.0.1:8000/dashboard/overview"
            target="_blank"
            rel="noopener noreferrer"
            className="text-gray-700 hover:text-green-600 font-medium transition"
          >
            📊 Tableau de bord
          </a>

          {loggedIn ? (
            <>
              <Link
                to="/account"
                className="text-gray-700 hover:text-green-600 font-medium transition"
              >
                👤 Mon compte
              </Link>
              <button
                onClick={handleLogout}
                className="text-red-500 hover:text-red-600 font-medium transition"
              >
                Déconnexion
              </button>
            </>
          ) : (
            <Link
              to="/login"
              className="bg-green-600 hover:bg-green-700 text-white font-semibold px-4 py-2 rounded-lg transition"
            >
              Connexion client
            </Link>
          )}
        </nav>

        {/* === Burger Menu Mobile === */}
        <button
          onClick={toggleMenu}
          className="md:hidden text-gray-700 hover:text-green-600 transition"
        >
          {menuOpen ? <X size={28} /> : <Menu size={28} />}
        </button>
      </div>

      {/* === Menu Mobile === */}
      <div
        className={`md:hidden fixed top-0 right-0 h-full w-64 bg-white shadow-lg transform transition-transform duration-300 ${
          menuOpen ? "translate-x-0" : "translate-x-full"
        }`}
      >
        <div className="flex items-center justify-between p-4 border-b border-gray-200">
          <span className="text-xl font-bold text-green-600">Navigation</span>
          <button
            onClick={closeMenu}
            className="text-gray-600 hover:text-green-600"
          >
            <X size={26} />
          </button>
        </div>

        <nav className="flex flex-col space-y-4 p-4 text-gray-700 font-medium">
          <Link to="/" onClick={closeMenu}>
            🍣 Menu
          </Link>
          <Link to="/orders" onClick={closeMenu}>
            🧾 Commandes
          </Link>
          <a
            href="http://127.0.0.1:8000/dashboard/overview"
            target="_blank"
            rel="noopener noreferrer"
            onClick={closeMenu}
          >
            📊 Tableau de bord
          </a>

          {loggedIn ? (
            <>
              <Link to="/account" onClick={closeMenu}>
                👤 Mon compte
              </Link>
              <button
                onClick={() => {
                  handleLogout();
                  closeMenu();
                }}
                className="text-left text-red-500 hover:text-red-600 transition"
              >
                Déconnexion
              </button>
            </>
          ) : (
            <Link
              to="/login"
              onClick={closeMenu}
              className="bg-green-600 hover:bg-green-700 text-white font-semibold px-4 py-2 rounded-lg mt-4 text-center"
            >
              Connexion client
            </Link>
          )}
        </nav>
      </div>

      {/* === Overlay fond flou quand menu ouvert === */}
      {menuOpen && (
        <div
          className="fixed inset-0 bg-black bg-opacity-25 backdrop-blur-sm md:hidden"
          onClick={closeMenu}
        ></div>
      )}
    </header>
  );
}
