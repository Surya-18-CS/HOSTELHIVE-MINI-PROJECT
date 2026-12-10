/**
 * HOSTELHIVE — LOGIN LIQUID-CURTAIN ANIMATION CONTROLLER
 * Animation-only module: slides a translucent frosted glass curtain smoothly
 * horizontally across existing login/auth views without modifying UI design,
 * colours, branding, options, or authentication functionality.
 */
(function () {
  'use strict';

  var STORAGE_KEY = 'hh_curtain_transition';
  var REDUCED_MOTION =
    typeof window.matchMedia === 'function' &&
    window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  var AUTH_ROUTE_ORDER = [
    '/student/login',
    '/parent/login',
    '/warden/login',
    '/employee/login',
    '/owner-console/login',
    '/founder',
    '/student/register',
    '/forgot-password',
    '/reset-password',
  ];

  function isAuthPage() {
    if (document.querySelector('.hh-liquid-wrapper') || document.querySelector('.founder-card')) {
      return true;
    }
    var p = window.location.pathname || '';
    return (
      p.indexOf('/login') !== -1 ||
      p.indexOf('/register') !== -1 ||
      p.indexOf('/forgot-password') !== -1 ||
      p.indexOf('/reset-password') !== -1
    );
  }

  function routeRank(pathname) {
    for (var i = 0; i < AUTH_ROUTE_ORDER.length; i++) {
      if (pathname.indexOf(AUTH_ROUTE_ORDER[i]) !== -1) return i;
    }
    return -1;
  }

  function isAuthNavLink(anchor) {
    if (!anchor || !anchor.href) return false;
    if (anchor.target === '_blank' || anchor.hasAttribute('download')) return false;
    var hrefAttr = anchor.getAttribute('href') || '';
    if (!hrefAttr || hrefAttr.charAt(0) === '#' || hrefAttr.indexOf('javascript:') === 0) return false;
    try {
      var url = new URL(anchor.href, window.location.origin);
      if (url.origin !== window.location.origin) return false;
      return routeRank(url.pathname) !== -1;
    } catch (e) {
      return false;
    }
  }

  function computeDirection(targetPath) {
    var curRank = routeRank(window.location.pathname || '');
    var nextRank = routeRank(targetPath || '');
    if (curRank !== -1 && nextRank !== -1 && nextRank < curRank) {
      return 'prev';
    }
    return 'next';
  }

  function getTintForPage(pathname) {
    var path = pathname || window.location.pathname || '';
    if (path.indexOf('parent') !== -1 || path.indexOf('employee') !== -1) {
      return 'rgba(16, 185, 129, 0.18)';
    }
    if (path.indexOf('warden') !== -1) {
      return 'rgba(99, 102, 241, 0.2)';
    }
    if (path.indexOf('owner-console') !== -1 || path.indexOf('founder') !== -1) {
      return 'rgba(6, 182, 212, 0.2)';
    }
    return 'rgba(37, 99, 235, 0.18)';
  }

  function createCurtainStage(tint) {
    var existing = document.getElementById('hhCurtainStage');
    if (existing) existing.remove();
    var stage = document.createElement('div');
    stage.id = 'hhCurtainStage';
    stage.className = 'hh-curtain-stage';
    stage.setAttribute('aria-hidden', 'true');
    stage.style.setProperty('--hh-curtain-tint', tint || getTintForPage());
    stage.innerHTML =
      '<div class="hh-curtain-shell">' +
      '  <div class="hh-curtain"></div>' +
      '</div>';
    document.body.appendChild(stage);
    return stage;
  }

  function clearPreload() {
    document.documentElement.classList.remove('hh-curtain-preload');
    document.documentElement.removeAttribute('data-hh-curtain-dir');
  }

  function cleanupCurtainState() {
    clearPreload();
    document.body.classList.remove('hh-curtain-exiting');
    document.body.removeAttribute('data-hh-curtain-dir');
    var stage = document.getElementById('hhCurtainStage');
    if (stage) stage.remove();
  }

  function runArrivalCurtain() {
    var raw = null;
    try {
      raw = sessionStorage.getItem(STORAGE_KEY);
      sessionStorage.removeItem(STORAGE_KEY);
    } catch (e) {}

    if (REDUCED_MOTION) {
      cleanupCurtainState();
      return;
    }

    var dir = 'next';
    var hasPendingTransition = false;
    var tint = getTintForPage();

    if (raw) {
      try {
        var parsed = JSON.parse(raw);
        if (parsed && Date.now() - (parsed.ts || 0) < 4000) {
          hasPendingTransition = true;
          dir = parsed.dir === 'prev' ? 'prev' : 'next';
          if (parsed.tint) tint = parsed.tint;
        }
      } catch (e) {}
    }

    if (!hasPendingTransition) {
      // Gentle first-load curtain reveal on direct visit if preload wasn't set
      clearPreload();
      return;
    }

    var stage = createCurtainStage(tint);
    stage.setAttribute('data-dir', dir);
    stage.classList.add('is-visible', 'is-covering');

    // Force style calculation before releasing preload + sweeping out the curtain
    void stage.offsetWidth;

    requestAnimationFrame(function () {
      clearPreload();
      requestAnimationFrame(function () {
        stage.classList.remove('is-covering');
        stage.classList.add(dir === 'prev' ? 'is-leaving-prev' : 'is-leaving-next');
      });
    });

    window.setTimeout(function () {
      if (stage && stage.parentNode) stage.remove();
    }, 700);
  }

  function triggerExitCurtain(targetUrl) {
    if (REDUCED_MOTION) {
      window.location.href = targetUrl;
      return;
    }

    var parsedUrl = new URL(targetUrl, window.location.origin);
    var dir = computeDirection(parsedUrl.pathname);
    var tint = getTintForPage(parsedUrl.pathname);

    try {
      sessionStorage.setItem(
        STORAGE_KEY,
        JSON.stringify({ dir: dir, tint: tint, ts: Date.now() })
      );
    } catch (e) {}

    var stage = createCurtainStage(tint);
    stage.setAttribute('data-dir', dir);
    stage.classList.add('is-visible');

    // Force layout before adding active state for smooth 0.65s cubic-bezier sweep
    void stage.offsetWidth;

    document.body.setAttribute('data-hh-curtain-dir', dir);
    document.body.classList.add('hh-curtain-exiting');
    stage.classList.add('is-covering');

    window.setTimeout(function () {
      window.location.href = targetUrl;
    }, 390);
  }

  function sweepCardCurtain() {
    if (REDUCED_MOTION) return;
    var card = document.querySelector('.hh-liquid-card, .founder-card');
    if (!card) return;

    var clip = card.querySelector('.hh-card-curtain-clip');
    if (!clip) {
      clip = document.createElement('div');
      clip.className = 'hh-card-curtain-clip';
      clip.setAttribute('aria-hidden', 'true');
      clip.innerHTML = '<div class="hh-card-curtain-bar"></div>';
      card.appendChild(clip);
    }

    var bar = clip.querySelector('.hh-card-curtain-bar');
    if (bar) {
      bar.classList.remove('is-sweeping');
      void bar.offsetWidth;
      bar.classList.add('is-sweeping');
    }

    var inputs = card.querySelectorAll('.hh-liquid-input, .hh-liquid-standalone-input, .form-control');
    inputs.forEach(function (el) {
      el.classList.remove('hh-input-autofill-pulse');
      void el.offsetWidth;
      el.classList.add('hh-input-autofill-pulse');
    });
  }

  function bindInteractions() {
    var navigating = false;

    document.addEventListener('click', function (e) {
      if (e.defaultPrevented || navigating) return;
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;

      // 1. Existing navigation links between auth/login views
      var link = e.target && e.target.closest ? e.target.closest('a') : null;
      if (link && isAuthNavLink(link)) {
        // Skip same-page self links cleanly
        if (link.pathname === window.location.pathname && link.search === window.location.search) {
          return;
        }
        e.preventDefault();
        navigating = true;
        triggerExitCurtain(link.href);
        return;
      }

      // 2. Existing demo autofill buttons inside login cards
      var demoBtn = e.target && e.target.closest ? e.target.closest('button[onclick*="fill"]') : null;
      if (demoBtn) {
        window.setTimeout(sweepCardCurtain, 10);
      }
    });

    // Reset curtain state cleanly if restored via browser Back/Forward cache
    window.addEventListener('pageshow', function (event) {
      navigating = false;
      if (event.persisted) {
        cleanupCurtainState();
      }
    });
  }

  document.addEventListener('DOMContentLoaded', function () {
    if (!isAuthPage()) {
      clearPreload();
      return;
    }
    runArrivalCurtain();
    bindInteractions();
  });
})();
