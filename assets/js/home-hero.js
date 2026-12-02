(function () {
  'use strict';
  var hero = document.querySelector('[data-home-hero]');
  var navigation = document.querySelector('[data-hero-nav]');
  if (!hero || !navigation) return;

  var stage = hero.querySelector('.home-hero__stage');
  var menu = navigation.querySelector('details');
  var reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  var frame = 0;

  function update() {
    frame = 0;
    var top = hero.getBoundingClientRect().top;
    var distance = Math.max(1, hero.offsetHeight - stage.offsetHeight);
    var progress = reducedMotion.matches ? 0 : Math.min(1, Math.max(0, -top / distance));
    hero.style.setProperty('--sky-opacity', (progress * 0.48).toFixed(3));
    hero.style.setProperty('--sky-y', (progress * 61.8).toFixed(2) + '%');
    hero.style.setProperty('--profile-y', (-progress * 24).toFixed(2) + 'px');
    navigation.classList.toggle('is-scrolled', window.scrollY > 24);
  }

  function scheduleUpdate() {
    if (!frame) frame = requestAnimationFrame(update);
  }

  window.addEventListener('scroll', scheduleUpdate, { passive: true });
  window.addEventListener('resize', scheduleUpdate, { passive: true });
  window.addEventListener('pageshow', scheduleUpdate);
  if (reducedMotion.addEventListener) reducedMotion.addEventListener('change', scheduleUpdate);

  // Keep same-page navigation in this tab despite the legacy base target and
  // jQuery smooth-scroll handler used by the original academic page.
  document.addEventListener('click', function (event) {
    var link = event.target.closest('a[href^="#"]');
    if (!link || !link.closest('.hero-nav, .home-hero') || event.button !== 0 ||
        event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    var destination = document.getElementById(link.getAttribute('href').slice(1));
    if (!destination) return;
    event.preventDefault();
    event.stopPropagation();
    menu.open = false;
    var offset = destination === hero ? 0 : navigation.offsetHeight + 24;
    var position = destination.getBoundingClientRect().top + window.scrollY - offset;
    window.scrollTo({ top: Math.max(0, position), behavior: reducedMotion.matches ? 'instant' : 'smooth' });
    history.pushState(null, '', link.getAttribute('href'));
  }, true);

  document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape' && menu.open) {
      menu.open = false;
      menu.querySelector('summary').focus();
    }
  });
  document.addEventListener('click', function (event) {
    if (menu.open && !menu.contains(event.target)) menu.open = false;
  });
  update();
})();
