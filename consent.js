/*
 * Consent-gated Google Analytics 4.
 *
 * Nothing is requested from any Google analytics domain until the visitor
 * clicks "Accept analytics". The choice is stored in localStorage:
 *   analytics-consent     -> "granted" | "denied"
 *   analytics-consent-ts  -> ISO timestamp of the choice
 * Any element with [data-cookie-settings] reopens the banner.
 */
(function () {
  'use strict';

  var GA_ID = 'G-M1PCV11YL8';
  var KEY = 'analytics-consent';
  var KEY_TS = 'analytics-consent-ts';

  // Resolve privacy.html relative to this script, so the banner link works
  // from sub-folders (posts/) and from 404.html at any path.
  var script = document.currentScript;
  var base = script && script.src ? script.src : location.href;
  var PRIVACY_URL = new URL('privacy.html', base).href;

  var banner = null;
  var opener = null;
  var gaLoaded = false;

  function getChoice() {
    try {
      var v = localStorage.getItem(KEY);
      return v === 'granted' || v === 'denied' ? v : null;
    } catch (e) { return null; }
  }

  function setChoice(value) {
    try {
      localStorage.setItem(KEY, value);
      localStorage.setItem(KEY_TS, new Date().toISOString());
    } catch (e) { /* storage unavailable: choice applies to this page view only */ }
  }

  function loadAnalytics() {
    if (gaLoaded) return;
    gaLoaded = true;
    window['ga-disable-' + GA_ID] = false;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag('consent', 'default', {
      analytics_storage: 'granted',
      ad_storage: 'denied',
      ad_user_data: 'denied',
      ad_personalization: 'denied'
    });
    window.gtag('js', new Date());
    window.gtag('config', GA_ID);
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(GA_ID);
    document.head.appendChild(s);
  }

  function deleteGaCookies() {
    var host = location.hostname;
    var domains = ['', host, '.' + host, '.shuenyang.github.io'];
    document.cookie.split(';').forEach(function (c) {
      var name = c.split('=')[0].trim();
      if (name !== '_ga' && name.indexOf('_ga_') !== 0) return;
      domains.forEach(function (d) {
        document.cookie = name + '=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/' +
          (d ? '; domain=' + d : '') + '; SameSite=Lax';
      });
    });
  }

  function syncBodyPadding() {
    document.body.style.paddingBottom =
      banner && !banner.hidden ? banner.offsetHeight + 'px' : '';
  }

  function hideBanner() {
    if (!banner) return;
    banner.hidden = true;
    syncBodyPadding();
    if (opener && document.contains(opener)) opener.focus();
    opener = null;
  }

  function accept() {
    setChoice('granted');
    hideBanner();
    loadAnalytics();
  }

  function reject() {
    var wasLoaded = gaLoaded;
    setChoice('denied');
    window['ga-disable-' + GA_ID] = true;
    if (window.gtag) {
      window.gtag('consent', 'update', { analytics_storage: 'denied' });
    }
    deleteGaCookies();
    if (wasLoaded) {
      // gtag.js is already running on this page: reload so it is gone.
      location.reload();
      return;
    }
    hideBanner();
  }

  function buildBanner() {
    banner = document.createElement('div');
    banner.className = 'consent-banner';
    banner.setAttribute('role', 'region');
    banner.setAttribute('aria-label', 'Analytics consent');
    banner.hidden = true;
    banner.innerHTML =
      '<p class="consent-text" id="consent-text">This site uses Google Analytics to count visits ' +
      'only if you allow it. <a href="' + PRIVACY_URL + '">Privacy note</a></p>' +
      '<div class="consent-actions">' +
      '<button type="button" class="consent-btn" data-consent="granted">Accept analytics</button>' +
      '<button type="button" class="consent-btn" data-consent="denied">Reject</button>' +
      '</div>';
    banner.querySelector('[data-consent="granted"]').addEventListener('click', accept);
    banner.querySelector('[data-consent="denied"]').addEventListener('click', reject);
    // First in the DOM so keyboard and screen-reader users reach it first,
    // while it is shown fixed at the bottom of the viewport.
    document.body.insertBefore(banner, document.body.firstChild);
    window.addEventListener('resize', syncBodyPadding);
  }

  function showBanner(focus) {
    if (!banner) buildBanner();
    banner.hidden = false;
    syncBodyPadding();
    if (focus) banner.querySelector('.consent-btn').focus();
  }

  function init() {
    var choice = getChoice();
    if (choice === null) showBanner(false);

    var links = document.querySelectorAll('[data-cookie-settings]');
    Array.prototype.forEach.call(links, function (el) {
      el.addEventListener('click', function (ev) {
        ev.preventDefault();
        opener = el;
        showBanner(true);
      });
    });
  }

  // Load analytics as early as possible for returning visitors who accepted.
  if (getChoice() === 'granted') loadAnalytics();

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
