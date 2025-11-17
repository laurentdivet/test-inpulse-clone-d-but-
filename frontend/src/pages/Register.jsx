// ============================================================
// 🧾 Délice’Go – Page d’inscription (Frontend React + FastAPI)
// ------------------------------------------------------------
// Permet la création d’un compte client via l’API /api/auth/register.
// Gère les erreurs, la validation, et redirige vers /login après succès.
// ============================================================

import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { registerUser } from "../api/auth";

export default function Register() {
  const [form, setForm] = useState({
    name: "",
    email: "",
    password: "",
  });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  // ============================================================
  // 🧠 Gestion du formulaire
  // ============================================================
  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      await registerUser(form);
      navigate("/login"); // ✅ Redirige vers la page de connexion
    } catch (err) {
      setError(err.message || "Impossible de créer le compte.");
    } finally {
      setLoading(false);
    }
  };

  // ============================================================
  // 🎨 Rendu visuel
  // ============================================================
  return (
    <div className="pt-24 max-w-md mx-auto p-6">
      <h2 className="text-2xl font-bold mb-6 text-center text-gray-800">
        Créer un compte Délice’Go
      </h2>

      <form onSubmit={handleSubmit} className="space-y-4">
        <input
          type="text"
          name="name"
          placeholder="Nom complet"
          className="w-full border border-gray-300 p-2 rounded focus:ring-2 focus:ring-orange-400 outline-none"
          value={form.name}
          onChange={handleChange}
          required
        />

        <input
          type="email"
          name="email"
          placeholder="Email"
          className="w-full border border-gray-300 p-2 rounded focus:ring-2 focus:ring-orange-400 outline-none"
          value={form.email}
          onChange={handleChange}
          required
        />

        <input
          type="password"
          name="password"
          placeholder="Mot de passe"
          className="w-full border border-gray-300 p-2 rounded focus:ring-2 focus:ring-orange-400 outline-none"
          value={form.password}
          onChange={handleChange}
          required
        />

        <button
          type="submit"
          disabled={loading}
          className={`w-full py-2 rounded text-white font-medium transition ${
            loading
              ? "bg-orange-300 cursor-not-allowed"
              : "bg-orange-500 hover:bg-orange-600"
          }`}
        >
          {loading ? "Création en cours..." : "S’inscrire"}
        </button>
      </form>

      {error && (
        <p className="text-center text-red-500 mt-4 text-sm">{error}</p>
      )}

      <p className="text-center text-gray-500 text-sm mt-6">
        Déjà un compte ?{" "}
        <a
          href="/login"
          className="text-orange-500 hover:underline font-medium"
        >
          Se connecter
        </a>
      </p>
    </div>
  );
}
