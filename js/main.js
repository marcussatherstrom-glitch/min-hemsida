// Bastuboden – main.js
// Små funktioner som gör sidan levande. Allt är valfritt: utan JavaScript fungerar sidorna ändå.

(function () {
  'use strict';

  // 1. Meny-knappen på mobil
  var menuBtn = document.querySelector('.menu-btn');
  var nav = document.getElementById('nav');
  if (menuBtn && nav) {
    menuBtn.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }

  // 2. Filter och produktinfo ska vara stängda på mobil, öppna på dator
  var isMobile = window.matchMedia('(max-width: 820px)').matches;
  if (isMobile) {
    document.querySelectorAll('details[data-mobile-closed]').forEach(function (d) {
      d.removeAttribute('open');
    });
  }

  // 3. Välj storlek på produktsidan
  document.querySelectorAll('[data-pills]').forEach(function (group) {
    var pills = group.querySelectorAll('.pill');
    pills.forEach(function (pill) {
      pill.addEventListener('click', function () {
        pills.forEach(function (p) { p.setAttribute('aria-pressed', 'false'); });
        pill.setAttribute('aria-pressed', 'true');
      });
    });
  });

  // 4. Välj antal på produktsidan
  document.querySelectorAll('[data-qty]').forEach(function (box) {
    var output = box.querySelector('output');
    var value = 1;
    function set(n) {
      value = Math.min(99, Math.max(1, n));
      output.textContent = value;
    }
    box.querySelector('[data-qty-minus]').addEventListener('click', function () { set(value - 1); });
    box.querySelector('[data-qty-plus]').addEventListener('click', function () { set(value + 1); });
  });

  // 5. Formulär som inte är kopplade till något system ännu
  //    När du kopplar ett riktigt formulärsystem tar du bort data-placeholder-form på <form>.
  document.querySelectorAll('form[data-placeholder-form]').forEach(function (form) {
    form.addEventListener('submit', function (event) {
      event.preventDefault();
      var status = form.querySelector('[data-form-status]');
      if (status) { status.textContent = form.getAttribute('data-placeholder-form'); }
    });
  });
})();

// E-postlänk som byggs först i webbläsaren (skyddar mot adressinsamlare)
document.querySelectorAll('a.mail[data-u]').forEach(function(a){a.href='mailto:'+a.dataset.u+'@'+a.dataset.d;});
