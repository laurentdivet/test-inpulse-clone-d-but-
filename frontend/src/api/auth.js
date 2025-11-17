// ============================================================
// 🔐 Auth API — Délice’Go (React ↔ FastAPI v3.2 Secure ✅)
// ------------------------------------------------------------
// ✅ Connexion / Inscription / Déconnexion
// ✅ Vérification automatique du token
// ✅ Gestion propre des erreurs réseau et du token expiré
// ✅ Centralisation via Axios (header Authorization dynamique)
// ============================================================

import axios from "axios";

// === Base URL de l’API ===
const API_BASE =
  import.meta.env.VITE_API_URL?.replace(/\/$/, "") || "http://127.0.0.1:8000/api";

// === Configuration Axios ===
const api = axios.create({
  baseURL: API_BASE,
  headers: { "Content-Type": "application/json" },
});

// === Intercepteur global pour ajouter le token ===
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

// === Intercepteur global pour détecter une erreur d’auth ===
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      console.warn("⚠️ Token expiré ou invalide → déconnexion automatique.");
      logoutUser();
      window.location.href = "/login";
    }
    return Promise.reject(error);
  }
);

// ============================================================
// 🔑 Connexion utilisateur
// ------------------------------------------------------------
export async function loginUser(email, password) {
  try {
    const response = await api.post("/auth/login", { email, password });
    const { access_token, user } = response.data;

    if (!access_token) throw new Error("Token manquant dans la réponse.");

    localStorage.setItem("token", access_token);
    localStorage.setItem("user", JSON.stringify(user || {}));

    return { access_token, user };
  } catch (error) {
    console.error("❌ Erreur de connexion :", error);
    throw new Error(
      error.response?.data?.detail ||
        "Impossible de se connecter (vérifie tes identifiants)."
    );
  }
}

// ============================================================
// 🧾 Inscription utilisateur
// ------------------------------------------------------------
export async function registerUser(payload) {
  try {
    const response = await api.post("/auth/register", payload);
    return response.data;
  } catch (error) {
    console.error("❌ Erreur d’inscription :", error);
    throw new Error(
      error.response?.data?.detail ||
        "Échec de la création du compte (email déjà utilisé ?)"
    );
  }
}

// ============================================================
// 🚪 Déconnexion utilisateur
// ------------------------------------------------------------
export function logoutUser() {
  localStorage.removeItem("token");
  localStorage.removeItem("user");
  console.info("👋 Utilisateur déconnecté.");
}

// ============================================================
// ✅ Vérifie si l’utilisateur est connecté
// ------------------------------------------------------------
export function isLoggedIn() {
  const token = localStorage.getItem("token");
  return Boolean(token);
}

// ============================================================
// 🙍‍♂️ Récupère les infos du profil (depuis le backend)
// ------------------------------------------------------------
export async function fetchUserProfile() {
  try {
    const response = await api.get("/user/me");
    return response.data;
  } catch (error) {
    console.error("❌ Erreur récupération profil :", error);
    throw new Error("Impossible de récupérer le profil utilisateur.");
  }
}
