(function () {
  "use strict";
  function read(key) { try { return localStorage.getItem(key); } catch (error) { return null; } }
  function write(key, value) { try { localStorage.setItem(key, value); } catch (error) { /* storage unavailable */ } }

  document.addEventListener("click", function (event) {
    var target = event.target.closest("button");
    if (!target) return;
    if (target.hasAttribute("data-theme-toggle")) {
      var dark = document.documentElement.classList.toggle("dark");
      write("theme", dark ? "dark" : "light");
    }
    if (target.hasAttribute("data-menu")) {
      if (window.matchMedia("(max-width: 900px)").matches) {
        target.setAttribute("aria-expanded", String(document.body.classList.toggle("menu-open")));
      } else {
        var closed = document.documentElement.classList.toggle("nav-collapsed");
        target.setAttribute("aria-expanded", String(!closed));
        write("menu", closed ? "closed" : "open");
      }
    }
    if (target.hasAttribute("data-dismiss")) target.parentElement.remove();
    if (target.hasAttribute("data-print")) window.print();
  });

  document.addEventListener("change", function (event) {
    if (!event.target.hasAttribute("data-select-all")) return;
    document.querySelectorAll('input[name="ids"]').forEach(function (box) { box.checked = event.target.checked; });
  });

  // Close the account menu and the phone menu when clicking elsewhere.
  document.addEventListener("click", function (event) {
    document.querySelectorAll(".user-menu[open]").forEach(function (menu) {
      if (!menu.contains(event.target)) menu.open = false;
    });
    if (!event.target.closest("[data-menu], [data-sidebar]")) document.body.classList.remove("menu-open");
  });

  // Show progress and stop double clicks on sign in and sign up.
  document.querySelectorAll(".auth form").forEach(function (form) {
    form.addEventListener("submit", function () {
      var button = form.querySelector("button[type=submit]");
      button.disabled = true;
      button.textContent = "Please wait…";
    });
  });
  window.addEventListener("pageshow", function (event) {
    if (event.persisted) window.location.reload();
  });
})();
