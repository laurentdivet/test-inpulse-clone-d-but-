/* =========================================================
🧭 Inpulse-AI Clone — Active Sidebar Highlight (v9.15.4)
-----------------------------------------------------------
Détecte automatiquement la page actuelle et applique la 
classe "active" au lien correspondant dans la sidebar.
========================================================= */

document.addEventListener("DOMContentLoaded", function () {
  try {
    const currentPath = window.location.pathname.replace(/\/$/, ""); // ex: /dashboard/overview
    const links = document.querySelectorAll(".nav-link");

    links.forEach(link => {
      const href = link.getAttribute("href")?.replace(/\/$/, "");
      if (href && currentPath.includes(href)) {
        link.classList.add("active");
      } else {
        link.classList.remove("active");
      }
    });
  } catch (err) {
    console.error("Sidebar active link error:", err);
  }
});
