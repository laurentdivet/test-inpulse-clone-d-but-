// ============================================================
// 👤 Page "Mon compte" — Délice’Go (Frontend React + FastAPI)
// ------------------------------------------------------------
// ✅ Récupère le profil utilisateur depuis /api/user/me
// ✅ Gère les états : chargement, erreur, non connecté
// ✅ Bouton de déconnexion clair et sécurisé
// ✅ Design cohérent avec Header & Tailwind global
// ============================================================

import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { fetchUserProfile, logoutUser, isLoggedIn } from "../api/auth";
import Header from "../components/Header";

export default function Account() {
  const [user, setUser] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    // Si pas connecté → redirection vers /login
    if (!isLoggedIn()) {
      navigate("/login");
      return;
    }

    // Récupération du profil
    const loadProfile = async () => {
      try {
        const data = await fetchUserProfile();
        setUser(data);
      } catch (err) {
        console.error("❌ Erreur profil :", err);
        setError("Impossible de récupérer le profil utilisateur.");
      } finally {
        setLoading(false);
      }
    };

    loadProfile();
  }, [navigate]);

  const handleLogout = () => {
    logoutUser();
    navigate("/login");
  };

  // === État de chargement ===
  if (loading)
    return (
      <>
        <Header />
        <div className="min-h-screen flex items-center justify-center text-gray-600 pt-24">
          ⏳ Chargement de votre profil...
        </div>
      </>
    );

  // === État d’erreur ===
  if (error)
    return (
      <>
        <Header />
        <div className="min-h-screen flex flex-col items-center justify-center text-red-600 pt-24">
          <p className="mb-4">{error}</p>
          <button
            onClick={() => navigate("/login")}
            className="bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-lg"
          >
            Retour à la connexion
          </button>
        </div>
      </>
    );

  // === Page principale ===
  return (
    <>
      <Header />
      <main className="min-h-screen bg-gray-50 py-10 px-4 pt-24">
        <div className="max-w-md mx-auto bg-white shadow-md rounded-2xl p-6 text-center border border-gray-200">
          <h1 className="text-3xl font-extrabold text-green-600 mb-4">
            👤 Mon compte
          </h1>

          {user ? (
            <>
              <div className="text-left space-y-3 mb-6">
                <p>
                  <span className="font-semibold text-gray-700">Nom :</span>{" "}
                  {user.full_name || user.name || "—"}
                </p>
                <p>
                  <span className="font-semibold text-gray-700">Email :</span>{" "}
                  {user.email}
                </p>
                {user.city && (
                  <p>
                    <span className="font-semibold text-gray-700">Ville :</span>{" "}
                    {user.city}
                  </p>
                )}
                {user.phone && (
                  <p>
                    <span className="font-semibold text-gray-700">Téléphone :</span>{" "}
                    {user.phone}
                  </p>
                )}
              </div>

              <button
                onClick={handleLogout}
                className="bg-red-500 hover:bg-red-600 text-white font-semibold px-4 py-2 rounded-lg w-full transition"
              >
                Déconnexion
              </button>
            </>
          ) : (
            <p className="text-gray-500">
              Aucun profil utilisateur trouvé. Essayez de vous reconnecter.
            </p>
          )}
        </div>
      </main>
    </>
  );
}
