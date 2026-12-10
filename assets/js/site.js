/* Seoul Beauty Note — small, dependency-free behaviours.
   - mobile navigation
   - home category filter
   - table-of-contents highlight
   - Google Analytics 4 loader (opt-in by ID)
   - visitor counter with a quiet fallback
*/
(function () {
  "use strict";

  var d = document;

  /* ---------- Mobile navigation ---------- */
  var toggle = d.querySelector("[data-menu-toggle]");
  var mobileNav = d.querySelector("[data-mobile-nav]");

  if (toggle && mobileNav) {
    toggle.addEventListener("click", function () {
      var open = toggle.getAttribute("aria-expanded") === "true";
      toggle.setAttribute("aria-expanded", String(!open));
      mobileNav.classList.toggle("is-open", !open);
      toggle.setAttribute("aria-label", !open ? "Close menu" : "Open menu");
    });

    mobileNav.addEventListener("click", function (e) {
      if (e.target.closest("a")) {
        toggle.setAttribute("aria-expanded", "false");
        mobileNav.classList.remove("is-open");
      }
    });
  }

  /* ---------- Home category filter ---------- */
  var filters = d.querySelectorAll("[data-filter]");
  var cards = d.querySelectorAll("[data-category]");

  if (filters.length && cards.length) {
    filters.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var value = btn.getAttribute("data-filter");
        filters.forEach(function (b) {
          b.classList.toggle("is-active", b === btn);
          b.setAttribute("aria-pressed", b === btn ? "true" : "false");
        });
        var visible = 0;
        cards.forEach(function (card) {
          var show = value === "all" || card.getAttribute("data-category").indexOf(value) !== -1;
          card.classList.toggle("is-hidden", !show);
          if (show) visible += 1;
        });
        var grid = btn.closest(".section").querySelector(".card-grid");
        if (grid) grid.classList.toggle("is-single", visible === 1);
      });
    });
  }

  /* ---------- Table of contents highlight ---------- */
  /* ---------- Responsive tables ----------
     Tag each cell with its column heading so the table can stack into
     readable blocks on narrow screens without horizontal scrolling. */
  d.querySelectorAll(".table-wrap table").forEach(function (table) {
    var headers = Array.prototype.map.call(
      table.querySelectorAll("thead th"),
      function (th) { return th.textContent.trim(); }
    );
    if (!headers.length) return;
    table.querySelectorAll("tbody tr").forEach(function (row) {
      Array.prototype.forEach.call(row.children, function (cell, i) {
        if (headers[i] && !cell.getAttribute("data-label")) {
          cell.setAttribute("data-label", headers[i]);
        }
      });
    });
  });

  var tocLinks = d.querySelectorAll(".toc a[href^='#']");

  if (tocLinks.length && "IntersectionObserver" in window) {
    var byId = {};
    tocLinks.forEach(function (link) {
      byId[link.getAttribute("href").slice(1)] = link;
    });

    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        tocLinks.forEach(function (link) { link.removeAttribute("aria-current"); });
        var link = byId[entry.target.id];
        if (link) link.setAttribute("aria-current", "true");
      });
    }, { rootMargin: "-20% 0px -70% 0px", threshold: 0 });

    Object.keys(byId).forEach(function (id) {
      var section = d.getElementById(id);
      if (section) observer.observe(section);
    });
  }

  /* ---------- Google Analytics 4 ----------
     Set data-ga-id="G-XXXXXXXXXX" on <html> to switch analytics on.
     Nothing is requested while the attribute is empty. */
  var gaId = d.documentElement.getAttribute("data-ga-id");
  if (gaId && /^G-[A-Z0-9]{6,}$/i.test(gaId)) {
    var gtagScript = d.createElement("script");
    gtagScript.async = true;
    gtagScript.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(gaId);
    d.head.appendChild(gtagScript);

    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag("js", new Date());
    window.gtag("config", gaId, { anonymize_ip: true });
  }

  /* ---------- Visitor counter ----------
     A text badge from hits.sh, created only after the image loads so a
     blocked or offline request leaves no broken image. The badge's site key
     is the domain in data-site. */
  d.querySelectorAll("[data-visitor-counter]").forEach(function (box) {
    var site = box.getAttribute("data-site");
    if (!site || navigator.onLine === false) return;

    var img = new Image();
    img.alt = "Visitor count";
    img.width = 70;
    img.height = 20;
    img.referrerPolicy = "no-referrer";
    img.onload = function () {
      box.hidden = false;
      box.appendChild(img);
    };
    img.onerror = function () {
      box.hidden = true;
    };
    img.src = "https://hits.sh/" + encodeURIComponent(site) +
      ".svg?label=Visitors&color=b4553b&labelColor=efe6d6&style=flat";
  });

  /* ---------- Contact form (opens a pre-filled email draft) ---------- */
  var mailForm = d.querySelector("[data-mailto-form]");

  if (mailForm) {
    mailForm.addEventListener("submit", function (e) {
      e.preventDefault();
      var status = mailForm.querySelector("[data-form-status]");
      var email = mailForm.getAttribute("data-email");
      var name = (mailForm.elements.name.value || "").trim();
      var from = (mailForm.elements.email.value || "").trim();
      var topic = mailForm.elements.topic.value;
      var message = (mailForm.elements.message.value || "").trim();

      if (!name || !from || !message) {
        if (status) status.textContent = "Please add your name, email and a message.";
        return;
      }

      var subject = "[Seoul Beauty Note] " + topic;
      var body = "Name: " + name + "\nEmail: " + from + "\n\n" + message;
      window.location.href = "mailto:" + email +
        "?subject=" + encodeURIComponent(subject) +
        "&body=" + encodeURIComponent(body);

      if (status) {
        status.textContent = "Your email app should open with the message ready. If it does not, write to " + email + ".";
      }
    });
  }

  /* ---------- Footer year ---------- */
  d.querySelectorAll("[data-year]").forEach(function (el) {
    el.textContent = String(new Date().getFullYear());
  });
})();
