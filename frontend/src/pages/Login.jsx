// ============================================================
// 🔐 Délice’Go – Page de connexion (Frontend React + FastAPI)
// ------------------------------------------------------------
// Gère la connexion utilisateur via l’API /api/auth/login
// avec stockage du token JWT dans localStorage.
// ============================================================

import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { loginUser } from "../api/auth";

export default function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  // ============================================================
  // 🧠 Soumission du formulaire
  // ============================================================
  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      await loginUser(email, password);
      navigate("/"); // ✅ redirection vers page d’accueil
    } catch (err) {
      setError(err.message || "Impossible de se connecter.");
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
        Connexion à Délice’Go
      </h2>

      <form onSubmit={handleSubmit} className="space-y-4">
        <input
          type="email"
          placeholder="Email"
          className="w-full border border-gray-300 p-2 rounded focus:ring-2 focus:ring-orange-400 outline-none"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
        />

        <input
          type="password"
          placeholder="Mot de passe"
          className="w-full border border-gray-300 p-2 rounded focus:ring-2 focus:ring-orange-400 outline-none"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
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
          {loading ? "Connexion en cours..." : "Se connecter"}
        </button>
      </form>

      {error && (
        <p className="text-center text-red-500 mt-4 text-sm">{error}</p>
      )}

      <p className="text-center text-gray-500 text-sm mt-6">
        Pas encore de compte ?{" "}
        <a
          href="/register"
          className="text-orange-500 hover:underline font-medium"
        >
          Créez-en un ici
        </a>
      </p>
    </div>
  );
}
