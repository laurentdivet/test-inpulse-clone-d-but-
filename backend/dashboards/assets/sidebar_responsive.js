/* =========================================================
📱 Inpulse-AI Clone – Sidebar Responsive (v9.15.5)
-----------------------------------------------------------
- Ajoute un bouton hamburger sur mobile (<900px)
- Permet d’ouvrir/fermer la sidebar avec une animation
- Ferme automatiquement au clic sur un lien
========================================================= */

document.addEventListener("DOMContentLoaded", function () {
  const sidebar = document.querySelector('[style*="position: fixed"]');
  if (!sidebar) return;

  // Crée un overlay
  const overlay = document.createElement("div");
  overlay.id = "sidebar-overlay";
  overlay.style.cssText = `
    position: fixed;
    top: 0; left: 0;
    width: 100vw; height: 100vh;
    background: rgba(0,0,0,0.4);
    opacity: 0;
    visibility: hidden;
    transition: all 0.3s ease;
    z-index: 900;
  `;
  document.body.appendChild(overlay);

  // Crée un bouton hamburger
  const toggle = document.createElement("div");
  toggle.id = "sidebar-toggle";
  toggle.innerHTML = "☰";
  toggle.style.cssText = `
    position: fixed;
    top: 14px;
    left: 16px;
    font-size: 24px;
    color: #1e3a8a;
    cursor: pointer;
    z-index: 1100;
    display: none;
    background: white;
    border-radius: 8px;
    padding: 4px 10px;
    box-shadow: 0 2px 6px rgba(0,0,0,0.15);
  `;
  document.body.appendChild(toggle);

  // Gestion ouverture / fermeture
  const openSidebar = () => {
    sidebar.style.transform = "translateX(0)";
    overlay.style.opacity = "1";
    overlay.style.visibility = "visible";
  };

  const closeSidebar = () => {
    sidebar.style.transform = "translateX(-260px)";
    overlay.style.opacity = "0";
    overlay.style.visibility = "hidden";
  };

  toggle.addEventListener("click", openSidebar);
  overlay.addEventListener("click", closeSidebar);

  document.querySelectorAll(".nav-link").forEach(link => {
    link.addEventListener("click", closeSidebar);
  });

  // Réagit au redimensionnement
  const handleResize = () => {
    if (window.innerWidth <= 900) {
      toggle.style.display = "block";
      sidebar.style.transform = "translateX(-260px)";
      sidebar.style.transition = "transform 0.3s ease";
    } else {
      toggle.style.display = "none";
      sidebar.style.transform = "translateX(0)";
      overlay.style.opacity = "0";
      overlay.style.visibility = "hidden";
    }
  };

  window.addEventListener("resize", handleResize);
  handleResize(); // init au chargement
});
