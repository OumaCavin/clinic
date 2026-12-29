/*
 * Cavin Otieno Medical Clinic - global behaviour.
 *
 * Every enhancement here is progressive: the site stays fully usable when
 * JavaScript is unavailable.
 */
(function () {
    'use strict';

    function initStickyNavbar() {
        var navbar = document.querySelector('.navbar');
        if (!navbar) {
            return;
        }
        var apply = function () {
            if (window.scrollY > 100) {
                navbar.classList.add('scrolled');
                navbar.style.background = 'rgba(255, 255, 255, 0.98)';
                navbar.style.boxShadow = '0 2px 20px rgba(0, 0, 0, 0.15)';
            } else {
                navbar.classList.remove('scrolled');
                navbar.style.background = 'rgba(255, 255, 255, 0.95)';
                navbar.style.boxShadow = '0 2px 20px rgba(0, 0, 0, 0.1)';
            }
        };
        apply();
        window.addEventListener('scroll', apply, { passive: true });
    }

    function initSmoothScroll() {
        document.querySelectorAll('a[href^="#"]').forEach(function (anchor) {
            anchor.addEventListener('click', function (event) {
                var selector = this.getAttribute('href');
                if (!selector || selector === '#') {
                    return;
                }
                var target = document.querySelector(selector);
                if (!target) {
                    return;
                }
                event.preventDefault();
                target.scrollIntoView({ behavior: 'smooth', block: 'start' });
            });
        });
    }

    function initRevealOnScroll() {
        var elements = document.querySelectorAll('.card, .section-title, .hero-content');
        if (!elements.length || !('IntersectionObserver' in window)) {
            elements.forEach(function (element) {
                element.classList.add('fade-in-up');
            });
            return;
        }
        var observer = new IntersectionObserver(function (entries) {
            entries.forEach(function (entry) {
                if (entry.isIntersecting) {
                    entry.target.classList.add('fade-in-up');
                    observer.unobserve(entry.target);
                }
            });
        }, { threshold: 0.1, rootMargin: '0px 0px -50px 0px' });
        elements.forEach(function (element) {
            observer.observe(element);
        });
    }

    function initBackToTop() {
        var button = document.querySelector('.back-to-top');
        if (!button) {
            return;
        }
        var toggle = function () {
            button.classList.toggle('visible', window.scrollY > 400);
        };
        toggle();
        window.addEventListener('scroll', toggle, { passive: true });
        button.addEventListener('click', function () {
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
    }

    function initFlashDismiss() {
        document.querySelectorAll('[data-dismiss-flash]').forEach(function (button) {
            button.addEventListener('click', function () {
                var alert = this.closest('.alert');
                if (alert) {
                    alert.remove();
                }
            });
        });
    }

    document.addEventListener('DOMContentLoaded', function () {
        initStickyNavbar();
        initSmoothScroll();
        initRevealOnScroll();
        initBackToTop();
        initFlashDismiss();
    });
})();
