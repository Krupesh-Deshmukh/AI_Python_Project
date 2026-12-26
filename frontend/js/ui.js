/**
 * Shared UI utilities: theme switcher, navigation, mobile drawer, toasts, and safe HTML escaping.
 */
(function () {
  function escapeHtml(value) {
    return String(value ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function showToast(message, type = "info") {
    const container = document.getElementById("toast-container");
    if (!container) return;
    const el = document.createElement("div");
    el.className = `toast ${type}`;
    el.textContent = message;
    container.appendChild(el);
    setTimeout(() => {
      el.style.opacity = "0";
      el.style.transform = "translateY(8px)";
      el.style.transition = "all 0.25s ease";
      setTimeout(() => el.remove(), 260);
    }, 3600);
  }

  function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    localStorage.setItem("talentlens_theme", theme);
    const sun = document.getElementById("icon-sun");
    const moon = document.getElementById("icon-moon");
    if (sun && moon) {
      sun.classList.toggle("hidden", theme === "light");
      moon.classList.toggle("hidden", theme !== "light");
    }
  }

  function initTheme(onThemeChange) {
    const saved = localStorage.getItem("talentlens_theme") || "dark";
    applyTheme(saved);
    const toggleBtn = document.getElementById("theme-toggle");
    if (toggleBtn) {
      toggleBtn.addEventListener("click", () => {
        const current = document.documentElement.getAttribute("data-theme") || "dark";
        const next = current === "dark" ? "light" : "dark";
        applyTheme(next);
        if (typeof onThemeChange === "function") onThemeChange(next);
      });
    }
  }

  function switchView(viewName) {
    const views = document.querySelectorAll(".app-view");
    views.forEach((v) => v.classList.toggle("active", v.id === `view-${viewName}`));

    document.querySelectorAll("[data-view-target]").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.viewTarget === viewName);
    });

    const drawer = document.getElementById("mobile-drawer");
    if (drawer) drawer.classList.remove("open");

    window.scrollTo({ top: 0, behavior: "smooth" });
    document.dispatchEvent(new CustomEvent("talentlens:viewchange", { detail: { viewName } }));
  }

  function initRevealObserver() {
    const targets = document.querySelectorAll(".reveal");
    if (!("IntersectionObserver" in window)) {
      targets.forEach((el) => el.classList.add("visible"));
      return;
    }
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("visible");
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.1 }
    );
    targets.forEach((el) => observer.observe(el));
  }

  function animateGauge(circleId, valueId, score, suffix = "") {
    const circle = document.getElementById(circleId);
    const label = document.getElementById(valueId);
    const radius = 52;
    const circumference = 2 * Math.PI * radius;
    const clamped = Math.max(0, Math.min(100, Number(score) || 0));

    if (circle) {
      circle.setAttribute("stroke-dasharray", String(circumference));
      const offset = circumference - (clamped / 100) * circumference;
      requestAnimationFrame(() => {
        circle.style.strokeDashoffset = String(offset);
      });
      if (clamped >= 75) {
        circle.style.stroke = "#10b981";
      } else if (clamped >= 55) {
        circle.style.stroke = "#22d3ee";
      } else if (clamped >= 40) {
        circle.style.stroke = "#f59e0b";
      } else {
        circle.style.stroke = "#f43f5e";
      }
    }
    if (label) {
      label.textContent = `${clamped.toFixed(1)}${suffix}`;
    }
  }

  window.UI = {
    escapeHtml,
    showToast,
    initTheme,
    switchView,
    initRevealObserver,
    animateGauge
  };
})();
