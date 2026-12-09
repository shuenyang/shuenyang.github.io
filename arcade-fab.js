/*
 * Floating "Arcade" launcher: keep it clear of the analytics consent banner.
 *
 * consent.js inserts .consent-banner (fixed to the bottom of the viewport)
 * when a choice is pending or "Cookie settings" is clicked. This script only
 * measures that banner and publishes its height as --consent-h on <html>;
 * site.css lifts the launcher by that amount. consent.js is not modified.
 */
(function () {
  'use strict';

  var root = document.documentElement;

  function track(banner) {
    function update() {
      var h = banner.hidden ? 0 : banner.offsetHeight;
      root.style.setProperty('--consent-h', h + 'px');
    }
    if ('ResizeObserver' in window) new ResizeObserver(update).observe(banner);
    new MutationObserver(update).observe(banner, { attributes: true, attributeFilter: ['hidden'] });
    update();
  }

  function init() {
    var banner = document.querySelector('.consent-banner');
    if (banner) { track(banner); return; }
    // Not built yet (choice already stored): wait until "Cookie settings" creates it.
    var mo = new MutationObserver(function () {
      var b = document.querySelector('.consent-banner');
      if (b) { mo.disconnect(); track(b); }
    });
    mo.observe(document.body, { childList: true });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
