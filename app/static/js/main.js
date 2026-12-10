/**
 * HOSTELHIVE CORE APPLICATION JAVASCRIPT
 * Intelligent Campus Living
 */

/**
 * Global Dark / Light Theme Manager
 */
window.hhGetTheme = function () {
    try {
        return localStorage.getItem('hh-theme') || 'dark';
    } catch (e) {
        return 'dark';
    }
};

window.hhUpdateThemeUI = function (theme) {
    document.documentElement.setAttribute('data-bs-theme', theme);
    const icon = document.getElementById('hhThemeIcon');
    const label = document.getElementById('hhThemeLabel');
    if (icon) {
        if (theme === 'dark') {
            icon.className = 'bi bi-sun-fill text-warning';
            if (label) label.textContent = 'Light';
        } else {
            icon.className = 'bi bi-moon-stars-fill text-info';
            if (label) label.textContent = 'Dark';
        }
    }
};

window.hhSetTheme = function (theme) {
    try {
        localStorage.setItem('hh-theme', theme);
    } catch (e) {}
    window.hhUpdateThemeUI(theme);
};

window.hhToggleTheme = function () {
    const current = document.documentElement.getAttribute('data-bs-theme') || window.hhGetTheme();
    const next = current === 'dark' ? 'light' : 'dark';
    window.hhSetTheme(next);
};

/**
 * Universal Voice-to-Text Speech Recognition
 * Allows students to speak their issue description directly into forms.
 */
window.hhStartVoiceInput = function (targetInputId, statusElemId) {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    const targetInput = document.getElementById(targetInputId);
    const statusElem = statusElemId ? document.getElementById(statusElemId) : null;

    if (!SpeechRecognition) {
        alert('Voice dictation is not supported by your browser. Please try Chrome, Edge, or Safari.');
        return;
    }

    const recognition = new SpeechRecognition();
    recognition.lang = 'en-US';
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;

    if (statusElem) {
        statusElem.innerHTML = '<span class="text-danger fw-bold"><i class="bi bi-mic-fill animate-pulse"></i> Listening... Speak now</span>';
    }

    recognition.onresult = function (event) {
        const transcript = event.results[0][0].transcript;
        if (targetInput) {
            if (targetInput.value.trim()) {
                targetInput.value += ' ' + transcript;
            } else {
                targetInput.value = transcript;
            }
            // Trigger change event
            targetInput.dispatchEvent(new Event('input', { bubbles: true }));
        }
        if (statusElem) {
            statusElem.innerHTML = '<span class="text-success"><i class="bi bi-check-circle-fill"></i> Voice captured!</span>';
            setTimeout(() => { statusElem.innerHTML = ''; }, 3000);
        }
    };

    recognition.onerror = function (event) {
        if (statusElem) {
            statusElem.innerHTML = '<span class="text-muted small">Voice input cancelled or unavailable.</span>';
            setTimeout(() => { statusElem.innerHTML = ''; }, 3000);
        }
    };

    recognition.onend = function () {
        if (statusElem && statusElem.innerHTML.includes('Listening')) {
            statusElem.innerHTML = '';
        }
    };

    recognition.start();
};

/**
 * Image Live Preview Helper
 */
window.hhPreviewImage = function (inputElem, previewContainerId, previewImgId) {
    if (inputElem.files && inputElem.files[0]) {
        const reader = new FileReader();
        reader.onload = function (e) {
            const previewImg = document.getElementById(previewImgId);
            const container = document.getElementById(previewContainerId);
            if (previewImg) previewImg.src = e.target.result;
            if (container) container.classList.remove('d-none');
        };
        reader.readAsDataURL(inputElem.files[0]);
    }
};

/**
 * Global Smart Back Navigation
 * Seamlessly returns user to previous page if in history,
 * or safely falls back to appropriate role portal home or landing page.
 */
window.hhGoBack = function () {
    if (window.history.length > 1 && document.referrer && document.referrer.indexOf(window.location.host) !== -1) {
        window.history.back();
    } else {
        const path = window.location.pathname;
        if (path.startsWith('/student')) {
            window.location.href = '/student/dashboard';
        } else if (path.startsWith('/warden') || path.startsWith('/complaints/warden') || path.startsWith('/reports/warden') || path.startsWith('/mess/warden')) {
            window.location.href = '/warden/dashboard';
        } else if (path.startsWith('/employee')) {
            window.location.href = '/employee/dashboard';
        } else if (path.startsWith('/owner-console') || path.startsWith('/founder')) {
            window.location.href = '/owner-console/dashboard';
        } else {
            window.location.href = '/';
        }
    }
};

/**
 * Universal Smooth Draggable Widget Helper
 * Enables any floating element (dock or FAB) to be freely moved anywhere on screen
 * with touch & mouse support, boundary clamping, click protection, and localStorage persistence.
 */
window.hhMakeDraggable = function (elemId, storageKey, handleId) {
    const elem = document.getElementById(elemId);
    if (!elem) return;

    const handle = handleId ? (document.getElementById(handleId) || elem) : elem;

    // Restore saved position if available
    try {
        const savedPos = JSON.parse(localStorage.getItem(storageKey));
        if (savedPos && typeof savedPos.left === 'number' && typeof savedPos.top === 'number') {
            const rect = elem.getBoundingClientRect();
            const elemWidth = rect.width || elem.offsetWidth || 280;
            const elemHeight = rect.height || elem.offsetHeight || 50;
            const maxLeft = Math.max(0, window.innerWidth - elemWidth - 10);
            const maxTop = Math.max(0, window.innerHeight - elemHeight - 10);
            const clampedLeft = Math.min(Math.max(10, savedPos.left), maxLeft);
            const clampedTop = Math.min(Math.max(10, savedPos.top), maxTop);

            elem.style.left = clampedLeft + 'px';
            elem.style.top = clampedTop + 'px';
            elem.style.bottom = 'auto';
            elem.style.right = 'auto';
        }
    } catch (e) {}

    let isDragging = false;
    let hasMoved = false;
    let startX = 0;
    let startY = 0;
    let initialLeft = 0;
    let initialTop = 0;

    function getCoords(e) {
        if (e.touches && e.touches.length > 0) {
            return { x: e.touches[0].clientX, y: e.touches[0].clientY };
        }
        return { x: e.clientX, y: e.clientY };
    }

    function onStart(e) {
        // Only trigger on handle or element background (avoid buttons unless on handle)
        const target = e.target;
        if (handleId && !handle.contains(target) && target !== elem) {
            if (target.closest('a') || target.closest('button')) {
                return;
            }
        }

        const coords = getCoords(e);
        startX = coords.x;
        startY = coords.y;

        const rect = elem.getBoundingClientRect();
        initialLeft = rect.left;
        initialTop = rect.top;
        isDragging = true;
        hasMoved = false;

        document.addEventListener('mousemove', onMove, { passive: false });
        document.addEventListener('mouseup', onEnd);
        document.addEventListener('touchmove', onMove, { passive: false });
        document.addEventListener('touchend', onEnd);
    }

    function onMove(e) {
        if (!isDragging) return;

        const coords = getCoords(e);
        const dx = coords.x - startX;
        const dy = coords.y - startY;

        if (!hasMoved && Math.hypot(dx, dy) > 4) {
            hasMoved = true;
            elem.classList.add('is-dragging');
        }

        if (hasMoved) {
            if (e.cancelable) e.preventDefault();

            const rect = elem.getBoundingClientRect();
            const elemWidth = rect.width || elem.offsetWidth || 280;
            const elemHeight = rect.height || elem.offsetHeight || 50;
            const maxLeft = Math.max(0, window.innerWidth - elemWidth - 10);
            const maxTop = Math.max(0, window.innerHeight - elemHeight - 10);
            const newLeft = Math.min(Math.max(10, initialLeft + dx), maxLeft);
            const newTop = Math.min(Math.max(10, initialTop + dy), maxTop);

            elem.style.left = newLeft + 'px';
            elem.style.top = newTop + 'px';
            elem.style.bottom = 'auto';
            elem.style.right = 'auto';
        }
    }

    function onEnd(e) {
        if (!isDragging) return;
        isDragging = false;
        elem.classList.remove('is-dragging');

        document.removeEventListener('mousemove', onMove);
        document.removeEventListener('mouseup', onEnd);
        document.removeEventListener('touchmove', onMove);
        document.removeEventListener('touchend', onEnd);

        if (hasMoved) {
            const rect = elem.getBoundingClientRect();
            try {
                localStorage.setItem(storageKey, JSON.stringify({ left: rect.left, top: rect.top }));
            } catch (err) {}

            // Prevent firing click event on child buttons if dragged
            const captureClick = function (clickEvent) {
                clickEvent.stopImmediatePropagation();
                clickEvent.preventDefault();
                elem.removeEventListener('click', captureClick, true);
            };
            elem.addEventListener('click', captureClick, true);
        }
    }

    handle.addEventListener('mousedown', onStart);
    handle.addEventListener('touchstart', onStart, { passive: false });

    // Double-click on handle to reset to default position
    handle.addEventListener('dblclick', function () {
        try {
            localStorage.removeItem(storageKey);
        } catch (e) {}
        elem.style.left = '';
        elem.style.top = '';
        elem.style.bottom = '';
        elem.style.right = '';
    });
};

/**
 * Universal Resizable Dock System (Drag, 1-Click Preset Cycling & Double-Click Reset)
 * Supports continuous drag-scaling, presets (Compact 80%, Standard 100%, Large 125%),
 * real-time feedback indicator pill, and localStorage persistence.
 */
window.hhMakeResizable = function (elemId, handleId, storageKey, indicatorId) {
    const elem = document.getElementById(elemId);
    const handle = document.getElementById(handleId);
    if (!elem || !handle) return;

    const indicator = indicatorId ? document.getElementById(indicatorId) : elem.querySelector('.hh-dock-size-pill');

    const MIN_SCALE = 0.70;
    const MAX_SCALE = 1.35;
    const PRESETS = [0.80, 1.00, 1.25];

    let currentScale = 1.00;
    try {
        const saved = parseFloat(localStorage.getItem(storageKey));
        if (!isNaN(saved) && saved >= MIN_SCALE && saved <= MAX_SCALE) {
            currentScale = saved;
        }
    } catch (e) {}

    function updateTransformOrigin() {
        const rect = elem.getBoundingClientRect();
        const isRight = rect.left > (window.innerWidth / 2);
        const isTop = rect.top < (window.innerHeight / 2);
        elem.style.transformOrigin = `${isTop ? 'top' : 'bottom'} ${isRight ? 'right' : 'left'}`;
    }

    let hideTimer = null;
    function showIndicator(text) {
        if (!indicator) return;
        indicator.textContent = text;
        indicator.classList.add('is-visible');
        clearTimeout(hideTimer);
        hideTimer = setTimeout(function () {
            indicator.classList.remove('is-visible');
        }, 1200);
    }

    function applyScale(scale, save) {
        currentScale = Math.min(MAX_SCALE, Math.max(MIN_SCALE, Math.round(scale * 100) / 100));
        updateTransformOrigin();
        elem.style.setProperty('--hh-dock-scale', currentScale);
        document.documentElement.style.setProperty('--hh-dock-scale', currentScale);
        if (save) {
            try {
                localStorage.setItem(storageKey, currentScale.toFixed(2));
            } catch (e) {}
        }
    }

    // Apply initial scale on load
    applyScale(currentScale, false);

    let isResizing = false;
    let hasMoved = false;
    let startX = 0;
    let startY = 0;
    let startScale = 1.0;

    function getCoords(e) {
        if (e.touches && e.touches.length > 0) {
            return { x: e.touches[0].clientX, y: e.touches[0].clientY };
        }
        return { x: e.clientX, y: e.clientY };
    }

    function onResizeStart(e) {
        e.stopPropagation();
        const coords = getCoords(e);
        startX = coords.x;
        startY = coords.y;
        startScale = currentScale;
        isResizing = true;
        hasMoved = false;

        updateTransformOrigin();
        elem.classList.add('is-resizing');

        document.addEventListener('mousemove', onResizeMove, { passive: false });
        document.addEventListener('mouseup', onResizeEnd);
        document.addEventListener('touchmove', onResizeMove, { passive: false });
        document.addEventListener('touchend', onResizeEnd);
    }

    function onResizeMove(e) {
        if (!isResizing) return;
        const coords = getCoords(e);
        const dx = coords.x - startX;
        const dy = coords.y - startY;

        if (!hasMoved && Math.hypot(dx, dy) > 4) {
            hasMoved = true;
        }

        if (hasMoved) {
            if (e.cancelable) e.preventDefault();
            // Dragging right or down increases scale; dragging left or up decreases
            const delta = (dx - dy) / 240;
            const newScale = Math.min(MAX_SCALE, Math.max(MIN_SCALE, startScale + delta));
            applyScale(newScale, false);
            showIndicator(`${Math.round(currentScale * 100)}%`);
        }
    }

    function onResizeEnd(e) {
        if (!isResizing) return;
        isResizing = false;
        elem.classList.remove('is-resizing');

        document.removeEventListener('mousemove', onResizeMove);
        document.removeEventListener('mouseup', onResizeEnd);
        document.removeEventListener('touchmove', onResizeMove);
        document.removeEventListener('touchend', onResizeEnd);

        if (hasMoved) {
            applyScale(currentScale, true);
            showIndicator(`${Math.round(currentScale * 100)}%`);
        } else {
            // Click without drag: cycle through presets (Compact 80% -> Normal 100% -> Large 125%)
            let nextPreset = PRESETS[0];
            if (currentScale < 0.90) {
                nextPreset = 1.00;
            } else if (currentScale < 1.15) {
                nextPreset = 1.25;
            } else {
                nextPreset = 0.80;
            }
            applyScale(nextPreset, true);
            const label = nextPreset === 0.80 ? 'Compact (80%)' : (nextPreset === 1.25 ? 'Large (125%)' : 'Normal (100%)');
            showIndicator(label);
        }
    }

    handle.addEventListener('mousedown', onResizeStart);
    handle.addEventListener('touchstart', onResizeStart, { passive: false });

    // Double-click on resize handle resets size to 100%
    handle.addEventListener('dblclick', function (e) {
        e.stopPropagation();
        applyScale(1.00, true);
        showIndicator('100% (Default)');
    });
};

/**
 * Animated Counter Numbers for Statistics
 * Smoothly animates numbers in .hh-stat-value on page load with an ease-out curve.
 */
window.hhAnimateCounters = function () {
    const counters = document.querySelectorAll('.hh-stat-value');
    counters.forEach(function (counter) {
        if (counter.dataset.animated) return;
        const rawText = counter.textContent.trim();

        // Match prefix, number, decimals, suffix (e.g. "420", "98%", "₹1,200")
        const match = rawText.match(/^([^\d]*)([\d,]+)(\.[0-9]+)?(.*)$/);
        if (!match) return;

        const prefix = match[1] || '';
        const targetNumber = parseInt(match[2].replace(/,/g, ''), 10);
        const decimals = match[3] || '';
        const suffix = match[4] || '';

        if (isNaN(targetNumber) || targetNumber === 0) return;

        counter.dataset.animated = 'true';
        const duration = 800; // ms
        const startTime = performance.now();

        function updateCounter(currentTime) {
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);
            
            // Ease-out cubic: 1 - (1 - t)^3
            const easedProgress = 1 - Math.pow(1 - progress, 3);
            const currentVal = Math.round(easedProgress * targetNumber);

            counter.textContent = prefix + currentVal.toLocaleString() + decimals + suffix;

            if (progress < 1) {
                requestAnimationFrame(updateCounter);
            } else {
                counter.textContent = rawText;
            }
        }

        requestAnimationFrame(updateCounter);
    });
};

/**
 * Row Resolution Highlight Helper
 */
window.hhFlashRow = function (rowElem) {
    if (rowElem) {
        rowElem.classList.add('row-success-flash');
        setTimeout(() => rowElem.classList.remove('row-success-flash'), 1500);
    }
};

document.addEventListener('DOMContentLoaded', function () {
    // Sync current theme UI
    window.hhUpdateThemeUI(window.hhGetTheme());

    // Initialize Draggable & Resizable Universal Dock & HiveMate FAB
    window.hhMakeDraggable('hhFloatingNav', 'hh-pos-nav', 'hhNavDragHandle');
    window.hhMakeResizable('hhFloatingNav', 'hhNavResizeHandle', 'hh-dock-scale', 'hhDockSizePill');
    window.hhMakeDraggable('hhHivemateFab', 'hh-pos-hivemate');

    // Auto-dismiss alert banners after 6 seconds
    const alerts = document.querySelectorAll('.alert-dismissible');
    alerts.forEach(function (alert) {
        setTimeout(function () {
            if (window.bootstrap && bootstrap.Alert && document.body.contains(alert)) {
                bootstrap.Alert.getOrCreateInstance(alert).close();
            }
        }, 6000);
    });

    // Reparent nested Bootstrap modals to document.body before display so card transforms/overflow never trap them
    document.addEventListener('show.bs.modal', function (e) {
        const modalEl = e.target;
        if (modalEl && modalEl.parentElement && modalEl.parentElement !== document.body) {
            document.body.appendChild(modalEl);
        }
    });

    // Run Animated Number Counters for Statistics
    window.hhAnimateCounters();

    // Form submission double-click prevention & automatic CSRF fallback injection
    const csrfMeta = document.querySelector('meta[name="csrf-token"]');
    const csrfToken = csrfMeta ? csrfMeta.getAttribute('content') : '';
    const forms = document.querySelectorAll('form');
    forms.forEach(function (form) {
        const methodInit = (form.getAttribute('method') || 'get').toLowerCase();
        if (methodInit === 'post' && csrfToken && !form.querySelector('input[name="csrf_token"]')) {
            const hiddenCsrf = document.createElement('input');
            hiddenCsrf.type = 'hidden';
            hiddenCsrf.name = 'csrf_token';
            hiddenCsrf.value = csrfToken;
            form.prepend(hiddenCsrf);
        }
        form.addEventListener('submit', function (e) {
            const method = (form.getAttribute('method') || 'get').toLowerCase();
            if (method === 'get') return;
            const submitBtn = e.submitter || form.querySelector('button[type="submit"]');
            if (submitBtn && !submitBtn.classList.contains('no-disable')) {
                if (!submitBtn.dataset.originalText) {
                    submitBtn.dataset.originalText = submitBtn.innerHTML;
                }
                setTimeout(function () {
                    submitBtn.disabled = true;
                    submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>Processing...';
                }, 0);
            }
        });
    });

    // Restore disabled submit buttons when returning via browser back/forward cache
    window.addEventListener('pageshow', function () {
        document.querySelectorAll('button[data-original-text]').forEach(function (btn) {
            btn.disabled = false;
            btn.innerHTML = btn.dataset.originalText;
        });
    });

    // Keyboard shortcut: Alt + LeftArrow triggers Back navigation
    document.addEventListener('keydown', function (e) {
        if (e.altKey && e.key === 'ArrowLeft') {
            const activeTag = document.activeElement ? document.activeElement.tagName.toLowerCase() : '';
            if (activeTag !== 'input' && activeTag !== 'textarea') {
                e.preventDefault();
                window.hhGoBack();
            }
        }
    });
});

// Register PWA Service Worker (caches only /static/* assets; never private/auth data)
if ('serviceWorker' in navigator) {
    window.addEventListener('load', function () {
        navigator.serviceWorker.register('/sw.js', { scope: '/' }).catch(function () {});
    });
}

// Register PWA Service Worker (caches only /static/* assets; never private/auth data)
if ('serviceWorker' in navigator) {
    window.addEventListener('load', function () {
        navigator.serviceWorker.register('/sw.js', { scope: '/' }).catch(function () {});
    });
}
