// ============================================================
// 🍱 Délice’Go – Header Deluxe Responsive (v3.0 Premium ✅)
// ------------------------------------------------------------
// ✅ Design 100% responsive (desktop + mobile burger)
// ✅ Logo Délice’Go fixe en haut
// ✅ Animation d’ouverture fluide
// ✅ Ombre dynamique quand on scrolle
// ============================================================

import React, { useState, useEffect } from "react";
import { Menu, X } from "lucide-react";

export default function Header() {
  const [menuOpen, setMenuOpen] = useState(false);
  const [scrolled, setScrolled] = useState(false);

  // === Écoute du scroll pour l’effet d’ombre ===
  useEffect(() => {
    const handleScroll = () => {
      setScrolled(window.scrollY > 10); // dès qu’on scrolle un peu
    };
    window.addEventListener("scroll", handleScroll);
    return () => window.removeEventListener("scroll", handleScroll);
  }, []);

  const toggleMenu = () => setMenuOpen(!menuOpen);
  const closeMenu = () => setMenuOpen(false);

  return (
    <header
      className={`fixed top-0 left-0 w-full z-50 transition-all duration-300 ${
        scrolled
          ? "bg-white shadow-md border-b border-gray-200 backdrop-blur-sm"
          : "bg-white border-b border-transparent"
      }`}
    >
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        {/* === Logo === */}
        <div className="flex items-center space-x-2">
          <img
            src="/logo-delicego.svg"
            alt="Délice’Go"
            className="h-10 w-auto"
          />
          <span className="text-2xl font-bold text-green-600 tracking-tight">
            Délice’Go
          </span>
        </div>

        {/* === Desktop Navigation === */}
        <nav className="hidden md:flex items-center space-x-8">
          <a
            href="/"
            className="text-gray-700 hover:text-green-600 font-medium transition"
          >
            Menu
          </a>
          <a
            href="/orders"
            className="text-gray-700 hover:text-green-600 font-medium transition"
          >
            Commandes
          </a>
          <a
            href="http://127.0.0.1:8000/dashboard/overview"
            target="_blank"
            rel="noopener noreferrer"
            className="text-gray-700 hover:text-green-600 font-medium transition"
          >
            Tableau de bord
          </a>
        </nav>

        {/* === Desktop Button === */}
        <div className="hidden md:block">
          <button className="bg-green-600 hover:bg-green-700 text-white font-semibold px-4 py-2 rounded-lg transition">
            Connexion client
          </button>
        </div>

        {/* === Mobile Burger === */}
        <button
          onClick={toggleMenu}
          className="md:hidden text-gray-700 hover:text-green-600 transition"
        >
          {menuOpen ? <X size={28} /> : <Menu size={28} />}
        </button>
      </div>

      {/* === Mobile Menu Slide === */}
      <div
        className={`md:hidden fixed top-0 right-0 h-full w-64 bg-white shadow-lg transform transition-transform duration-300 ${
          menuOpen ? "translate-x-0" : "translate-x-full"
        }`}
      >
        <div className="flex items-center justify-between p-4 border-b border-gray-200">
          <span className="text-xl font-bold text-green-600">Menu</span>
          <button onClick={closeMenu} className="text-gray-600 hover:text-green-600">
            <X size={26} />
          </button>
        </div>

        <nav className="flex flex-col space-y-4 p-4">
          <a
            href="/"
            onClick={closeMenu}
            className="text-gray-700 hover:text-green-600 font-medium"
          >
            🍣 Menu
          </a>
          <a
            href="/orders"
            onClick={closeMenu}
            className="text-gray-700 hover:text-green-600 font-medium"
          >
            🧾 Commandes
          </a>
          <a
            href="http://127.0.0.1:8000/dashboard/overview"
            target="_blank"
            rel="noopener noreferrer"
            onClick={closeMenu}
            className="text-gray-700 hover:text-green-600 font-medium"
          >
            📊 Tableau de bord
          </a>
          <button
            onClick={closeMenu}
            className="bg-green-600 hover:bg-green-700 text-white font-semibold px-4 py-2 rounded-lg mt-4"
          >
            Connexion client
          </button>
        </nav>
      </div>

      {/* Overlay semi-transparent quand le menu est ouvert */}
      {menuOpen && (
        <div
          className="fixed inset-0 bg-black bg-opacity-25 backdrop-blur-sm md:hidden"
          onClick={closeMenu}
        ></div>
      )}
    </header>
  );
}
