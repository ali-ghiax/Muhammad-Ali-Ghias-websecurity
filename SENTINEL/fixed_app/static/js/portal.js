(function () {
  "use strict";

  function qs(sel, root) {
    return (root || document).querySelector(sel);
  }

  function qsa(sel, root) {
    return Array.prototype.slice.call((root || document).querySelectorAll(sel));
  }

  var shell = qs(".app-shell");
  var toggle = qs("[data-menu-toggle]");
  var backdrop = qs("[data-sidebar-backdrop]");

  function setNav(open) {
    if (!shell) return;
    shell.classList.toggle("nav-open", open);
    if (toggle) toggle.setAttribute("aria-expanded", open ? "true" : "false");
  }

  if (toggle) {
    toggle.addEventListener("click", function () {
      setNav(!shell.classList.contains("nav-open"));
    });
  }
  if (backdrop) {
    backdrop.addEventListener("click", function () {
      setNav(false);
    });
  }

  qsa("[data-password-toggle]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var input = qs(btn.getAttribute("data-password-toggle"));
      if (!input) return;
      var show = input.type === "password";
      input.type = show ? "text" : "password";
      btn.setAttribute("aria-pressed", show ? "true" : "false");
      btn.textContent = show ? "Hide" : "Show";
    });
  });

  qsa("form[data-loading]").forEach(function (form) {
    form.addEventListener("submit", function () {
      var submit = qs("button[type='submit']", form);
      if (submit) {
        submit.classList.add("is-loading");
        submit.setAttribute("disabled", "disabled");
        submit.textContent = submit.getAttribute("data-loading-text") || "Working…";
      }
    });
  });

  qsa("[data-confirm-open]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var dialog = qs(btn.getAttribute("data-confirm-open"));
      if (dialog) dialog.classList.add("is-open");
    });
  });

  qsa("[data-confirm-close]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var dialog = btn.closest(".dialog-backdrop");
      if (dialog) dialog.classList.remove("is-open");
    });
  });

  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape") {
      setNav(false);
      qsa(".dialog-backdrop.is-open").forEach(function (d) {
        d.classList.remove("is-open");
      });
    }
  });
})();
