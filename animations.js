document.addEventListener("DOMContentLoaded", () => {
  // Auto-dismiss flash messages after 4.5s
  const flashContainer = document.getElementById("flashContainer");
  if (flashContainer) {
    setTimeout(() => {
      flashContainer.style.transition = "opacity 0.4s ease";
      flashContainer.style.opacity = "0";
      setTimeout(() => flashContainer.remove(), 400);
    }, 4500);
  }

  // Smooth-scroll for on-page anchor links
  document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener("click", function (e) {
      const target = document.querySelector(this.getAttribute("href"));
      if (target) {
        e.preventDefault();
        target.scrollIntoView({ behavior: "smooth", block: "start" });
      }
    });
  });

  // Reveal-on-scroll for elements marked .fade-in that start below the fold
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.style.animationPlayState = "running";
      }
    });
  }, { threshold: 0.1 });

  document.querySelectorAll(".card").forEach(card => observer.observe(card));
});
