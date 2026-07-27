/* GlobalHire — front-end interactivity */

document.addEventListener("DOMContentLoaded", () => {
  initMobileNav();
  initUserDropdown();
  initFlashAutoDismiss();
  initScrollReveal();
  initTabs();
  initPasswordToggle();
  initConfirmDialogs();
  initProgressBars();
});

/* Mobile nav toggle */
function initMobileNav() {
  const toggle = document.getElementById("navToggle");
  const nav = document.getElementById("mainNav");
  if (!toggle || !nav) return;
  toggle.addEventListener("click", () => nav.classList.toggle("open"));
  document.querySelectorAll("#mainNav a").forEach((a) =>
    a.addEventListener("click", () => nav.classList.remove("open"))
  );
}

/* User avatar dropdown */
function initUserDropdown() {
  const btn = document.getElementById("userPillBtn");
  const dropdown = document.getElementById("userDropdown");
  if (!btn || !dropdown) return;

  btn.addEventListener("click", (e) => {
    e.stopPropagation();
    dropdown.classList.toggle("open");
  });
  document.addEventListener("click", () => dropdown.classList.remove("open"));
}

/* Auto-dismiss flash messages after a few seconds */
function initFlashAutoDismiss() {
  document.querySelectorAll(".flash").forEach((flash) => {
    setTimeout(() => {
      flash.style.transition = "opacity 0.4s ease, transform 0.4s ease";
      flash.style.opacity = "0";
      flash.style.transform = "translateY(-8px)";
      setTimeout(() => flash.remove(), 400);
    }, 5000);
  });
}

/* Fade/slide elements into view on scroll */
function initScrollReveal() {
  const items = document.querySelectorAll(".reveal");
  if (!items.length) return;

  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("in-view");
          observer.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.15 }
  );

  items.forEach((item) => observer.observe(item));
}

/* Simple tab system used on dashboards */
function initTabs() {
  document.querySelectorAll("[data-tabs]").forEach((tabGroup) => {
    const buttons = tabGroup.querySelectorAll(".tab-btn");
    const panels = tabGroup.querySelectorAll(".tab-panel");

    buttons.forEach((btn) => {
      btn.addEventListener("click", () => {
        const target = btn.getAttribute("data-tab-target");

        buttons.forEach((b) => b.classList.remove("active"));
        panels.forEach((p) => p.classList.remove("active"));

        btn.classList.add("active");
        const panel = tabGroup.querySelector(`.tab-panel[data-tab="${target}"]`);
        if (panel) panel.classList.add("active");
      });
    });
  });
}

/* Show/hide password fields */
function initPasswordToggle() {
  document.querySelectorAll("[data-toggle-password]").forEach((toggle) => {
    toggle.addEventListener("click", () => {
      const targetId = toggle.getAttribute("data-toggle-password");
      const input = document.getElementById(targetId);
      if (!input) return;
      const isHidden = input.type === "password";
      input.type = isHidden ? "text" : "password";
      toggle.textContent = isHidden ? "Hide" : "Show";
    });
  });
}

/* Apply progress bar widths from data-progress (avoids Jinja in inline styles) */
function initProgressBars() {
  document.querySelectorAll("[data-progress]").forEach((bar) => {
    const value = Math.min(100, Math.max(0, Number(bar.getAttribute("data-progress")) || 0));
    bar.style.width = value + "%";
  });
}

/* Confirm before destructive actions (delete job/user, etc.) */
function initConfirmDialogs() {
  document.querySelectorAll("[data-confirm]").forEach((form) => {
    form.addEventListener("submit", (e) => {
      const message = form.getAttribute("data-confirm") || "Are you sure?";
      if (!window.confirm(message)) {
        e.preventDefault();
      }
    });
  });
}
