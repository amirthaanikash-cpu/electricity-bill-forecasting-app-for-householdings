document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("forecastForm");
  if (!form) return;

  form.addEventListener("submit", () => {
    const btn = form.querySelector("button[type=submit]");
    if (btn) {
      btn.disabled = true;
      btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Generating forecast...';
    }
  });
});
