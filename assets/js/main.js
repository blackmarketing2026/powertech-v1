/**
 * Powertech Performance - Main JavaScript
 */

(function () {
  "use strict";

  // Mobile Navigation Toggle
  document.querySelectorAll(".nav-toggle").forEach(function (btn) {
    btn.addEventListener("click", function () {
      btn.classList.toggle("active");
      var nav = btn.closest(".fc-nav");
      if (nav) {
        var items = nav.querySelector(".nav-items");
        if (items) items.classList.toggle("open");
      }
    });
  });

  // Close mobile nav when clicking a link
  document.querySelectorAll(".nav-items a").forEach(function (link) {
    link.addEventListener("click", function () {
      var items = link.closest(".nav-items");
      if (items && items.classList.contains("open")) {
        items.classList.remove("open");
        var toggle = items.closest(".fc-nav").querySelector(".nav-toggle");
        if (toggle) toggle.classList.remove("active");
      }
    });
  });

  // Smooth scroll for anchor links
  document.querySelectorAll('a[href^="#"]').forEach(function (anchor) {
    anchor.addEventListener("click", function (e) {
      var targetId = this.getAttribute("href");
      if (targetId === "#") return;
      var target = document.querySelector(targetId);
      if (target) {
        e.preventDefault();
        target.scrollIntoView({ behavior: "smooth", block: "start" });
      }
    });
  });

  // Static form fallback until a real backend is connected.
  document.querySelectorAll(".fc-form").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      if (form.getAttribute("action") === "#") {
        e.preventDefault();
        var note = form.querySelector(".fc-form-note");
        if (note) {
          note.textContent = "Danke. Das Formular braucht noch eine Backend-Verbindung, bevor Anfragen verschickt werden.";
        }
      }
    });
  });

  // Lazy load images that are below the fold
  if ("IntersectionObserver" in window) {
    var imgObserver = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            var img = entry.target;
            if (img.dataset.src) {
              img.src = img.dataset.src;
              img.removeAttribute("data-src");
            }
            imgObserver.unobserve(img);
          }
        });
      },
      { rootMargin: "200px" }
    );

    document.querySelectorAll("img[data-src]").forEach(function (img) {
      imgObserver.observe(img);
    });
  }
})();
