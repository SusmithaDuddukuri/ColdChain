try {
  if (localStorage.getItem("theme") === "dark") document.documentElement.classList.add("dark");
  if (localStorage.getItem("menu") === "closed") document.documentElement.classList.add("nav-collapsed");
} catch (error) { /* storage unavailable */ }
