(function () {
    'use strict';

    var root = document.documentElement;
    var THEME_KEY = 'portfolio-theme';

    // ---------- THEME TOGGLE ----------
    function applyTheme(theme) {
        root.setAttribute('data-theme', theme);
        try { localStorage.setItem(THEME_KEY, theme); } catch (_) { /* ignore */ }
    }

    (function initTheme() {
        var stored = null;
        try { stored = localStorage.getItem(THEME_KEY); } catch (_) { /* ignore */ }
        if (stored === 'light' || stored === 'dark') {
            applyTheme(stored);
        } else {
            var prefersDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
            applyTheme(prefersDark ? 'dark' : 'light');
        }
    })();

    var themeToggle = document.getElementById('themeToggle');
    if (themeToggle) {
        themeToggle.addEventListener('click', function () {
            var current = root.getAttribute('data-theme');
            applyTheme(current === 'dark' ? 'light' : 'dark');
        });
    }

    // ---------- MOBILE NAV ----------
    var navBurger = document.getElementById('navBurger');
    var navLinks = document.getElementById('navLinks');
    if (navBurger && navLinks) {
        navBurger.addEventListener('click', function () {
            navLinks.classList.toggle('open');
        });
        navLinks.querySelectorAll('a').forEach(function (a) {
            a.addEventListener('click', function () { navLinks.classList.remove('open'); });
        });
    }

    // ---------- SCROLL REVEAL ----------
    var revealEls = document.querySelectorAll('.reveal');
    if ('IntersectionObserver' in window) {
        var observer = new IntersectionObserver(function (entries) {
            entries.forEach(function (entry) {
                if (entry.isIntersecting) {
                    entry.target.classList.add('in-view');
                    observer.unobserve(entry.target);
                }
            });
        }, { threshold: 0.15 });
        revealEls.forEach(function (el) { observer.observe(el); });
    } else {
        revealEls.forEach(function (el) { el.classList.add('in-view'); });
    }

    // ---------- TYPED TEXT ----------
    var typedEl = document.getElementById('typedText');
    var phrases = ['games.', 'interfaces.', 'desktop apps.', 'fun things.'];
    var phraseIdx = 0, charIdx = 0, deleting = false;

    function typeLoop() {
        if (!typedEl) return;
        var current = phrases[phraseIdx];

        if (!deleting) {
            charIdx++;
            typedEl.textContent = current.slice(0, charIdx);
            if (charIdx === current.length) {
                deleting = true;
                setTimeout(typeLoop, 1400);
                return;
            }
        } else {
            charIdx--;
            typedEl.textContent = current.slice(0, charIdx);
            if (charIdx === 0) {
                deleting = false;
                phraseIdx = (phraseIdx + 1) % phrases.length;
            }
        }
        setTimeout(typeLoop, deleting ? 45 : 90);
    }
    typeLoop();

    // ---------- ANIMATED COUNTERS ----------
    var counters = document.querySelectorAll('.stat-num');
    function animateCounter(el) {
        var target = parseInt(el.getAttribute('data-count'), 10) || 0;
        var suffix = el.getAttribute('data-suffix') || '';
        var duration = 1200;
        var start = performance.now();

        function step(now) {
            var progress = Math.min((now - start) / duration, 1);
            var value = Math.floor(progress * target);
            el.textContent = value + suffix;
            if (progress < 1) requestAnimationFrame(step);
            else el.textContent = target + suffix;
        }
        requestAnimationFrame(step);
    }

    if ('IntersectionObserver' in window && counters.length) {
        var counterObserver = new IntersectionObserver(function (entries) {
            entries.forEach(function (entry) {
                if (entry.isIntersecting) {
                    animateCounter(entry.target);
                    counterObserver.unobserve(entry.target);
                }
            });
        }, { threshold: 0.6 });
        counters.forEach(function (el) { counterObserver.observe(el); });
    }

    // ---------- NAVBAR SCROLL STATE + BACK TO TOP ----------
    var toTopBtn = document.getElementById('toTop');
    window.addEventListener('scroll', function () {
        var scrolled = window.scrollY > 400;
        if (toTopBtn) toTopBtn.classList.toggle('visible', scrolled);
    });
    if (toTopBtn) {
        toTopBtn.addEventListener('click', function () {
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
    }

    // ---------- FOOTER YEAR ----------
    var yearEl = document.getElementById('year');
    if (yearEl) yearEl.textContent = new Date().getFullYear();

})();
