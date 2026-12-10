/**
 * HOSTELHIVE DASHBOARD & RESPONSIVE MOBILE DRAWER
 */

document.addEventListener('DOMContentLoaded', function () {
    const sidebar = document.querySelector('.hh-sidebar') || document.querySelector('.fc-sidebar');
    const isFounderSidebar = Boolean(sidebar && sidebar.classList.contains('fc-sidebar'));
    const topbarLeft = document.querySelector('.hh-topbar-left');
    const topbar = document.querySelector('.hh-topbar') || document.querySelector('.fc-topbar');
    
    // Create Backdrop if not present
    let backdrop = document.querySelector('.hh-sidebar-backdrop');
    if (!backdrop && sidebar) {
        backdrop = document.createElement('div');
        backdrop.className = 'hh-sidebar-backdrop';
        document.body.appendChild(backdrop);
    }

    // Automatically inject mobile hamburger menu button only if template has neither #sidebarToggle nor #hhMobileSidebarToggle
    if (topbarLeft && sidebar && !document.getElementById('sidebarToggle') && !document.getElementById('fcSidebarToggle') && !document.getElementById('hhMobileSidebarToggle')) {
        const mobileToggle = document.createElement('button');
        mobileToggle.type = 'button';
        mobileToggle.id = 'hhMobileSidebarToggle';
        mobileToggle.className = 'btn btn-sm btn-light border d-lg-none me-2 d-inline-flex align-items-center justify-content-center';
        mobileToggle.style.width = '36px';
        mobileToggle.style.height = '36px';
        mobileToggle.setAttribute('aria-label', 'Toggle Navigation Menu');
        mobileToggle.innerHTML = '<i class="bi bi-list fs-5"></i>';
        topbarLeft.prepend(mobileToggle);
    }

    // Also add a close button inside sidebar header on mobile
    const sidebarBrand = document.querySelector('.hh-sidebar-brand') || document.querySelector('.fc-sidebar-brand');
    if (sidebarBrand && sidebar && !document.getElementById('hhSidebarCloseBtn')) {
        const closeBtn = document.createElement('button');
        closeBtn.type = 'button';
        closeBtn.id = 'hhSidebarCloseBtn';
        closeBtn.className = 'btn btn-sm btn-outline-light d-lg-none position-absolute top-0 end-0 m-3 d-inline-flex align-items-center justify-content-center';
        closeBtn.style.width = '32px';
        closeBtn.style.height = '32px';
        closeBtn.setAttribute('aria-label', 'Close Menu');
        closeBtn.innerHTML = '<i class="bi bi-x-lg"></i>';
        sidebarBrand.style.position = 'relative';
        sidebarBrand.appendChild(closeBtn);

        closeBtn.addEventListener('click', closeMobileSidebar);
    }

    function openMobileSidebar() {
        if (sidebar) sidebar.classList.add('show');
        if (backdrop) backdrop.classList.add('show');
        document.body.classList.add('overflow-hidden');
    }

    function closeMobileSidebar() {
        if (sidebar) sidebar.classList.remove('show');
        if (backdrop) backdrop.classList.remove('show');
        document.body.classList.remove('overflow-hidden');
    }

    // --- Phone Always-Visible All-Options Ribbon + Full Grid Sheet (<= 991.98px) ---
    let optionsOverlay = null;
    let optionsSheet = null;

    function openAllOptionsSheet() {
        if (!optionsOverlay || !optionsSheet) return;
        closeMobileSidebar();
        optionsOverlay.classList.add('show');
        optionsSheet.classList.add('show');
        document.body.classList.add('overflow-hidden');
    }

    function closeAllOptionsSheet() {
        if (!optionsOverlay || !optionsSheet) return;
        optionsOverlay.classList.remove('show');
        optionsSheet.classList.remove('show');
        document.body.classList.remove('overflow-hidden');
    }

    if (sidebar && topbar && !document.getElementById('hhMobileOptionsRibbon')) {
        const navContainer = sidebar.querySelector('.hh-sidebar-nav') || sidebar.querySelector('.fc-sidebar-nav');
        if (navContainer) {
            const navLinksList = Array.from(navContainer.querySelectorAll('a.hh-nav-link, a.fc-nav-link'));
            if (navLinksList.length > 0) {
                const ribbon = document.createElement('nav');
                ribbon.id = 'hhMobileOptionsRibbon';
                ribbon.className = 'hh-mobile-options-ribbon d-lg-none d-print-none' + (isFounderSidebar ? ' hh-ribbon-dark' : '');
                ribbon.setAttribute('aria-label', 'All Portal Options');

                const allBtn = document.createElement('button');
                allBtn.type = 'button';
                allBtn.className = 'hh-mob-opt-pill hh-mob-opt-all';
                allBtn.innerHTML = '<i class="bi bi-grid-3x3-gap-fill"></i><span>All (' + navLinksList.length + ')</span>';
                allBtn.addEventListener('click', openAllOptionsSheet);
                ribbon.appendChild(allBtn);

                navLinksList.forEach(function (srcLink) {
                    const pill = document.createElement('a');
                    pill.href = srcLink.getAttribute('href') || '#';
                    pill.className = 'hh-mob-opt-pill' + (srcLink.classList.contains('active') ? ' active' : '');

                    const iconEl = srcLink.querySelector('i');
                    if (iconEl) {
                        const iClone = iconEl.cloneNode(true);
                        pill.appendChild(iClone);
                    }

                    const labelSpan = document.createElement('span');
                    const badgeEl = srcLink.querySelector('.badge');
                    let rawText = srcLink.textContent || '';
                    if (badgeEl) {
                        rawText = rawText.replace(badgeEl.textContent || '', '');
                    }
                    labelSpan.textContent = rawText.trim();
                    pill.appendChild(labelSpan);

                    if (badgeEl) {
                        const bClone = badgeEl.cloneNode(true);
                        bClone.classList.remove('ms-auto');
                        bClone.classList.add('hh-mob-opt-badge');
                        pill.appendChild(bClone);
                    }
                    ribbon.appendChild(pill);
                });

                const footerLogout = sidebar.querySelector('.hh-sidebar-footer a[href*="logout"], a[href*="logout"].btn-outline-danger');
                if (footerLogout && !navContainer.querySelector('a[href*="logout"]')) {
                    const outPill = document.createElement('a');
                    outPill.href = footerLogout.getAttribute('href') || '/logout';
                    outPill.className = 'hh-mob-opt-pill hh-mob-opt-logout';
                    outPill.innerHTML = '<i class="bi bi-box-arrow-right"></i><span>Logout</span>';
                    ribbon.appendChild(outPill);
                }

                topbar.insertAdjacentElement('afterend', ribbon);

                const activePill = ribbon.querySelector('.hh-mob-opt-pill.active');
                if (activePill && typeof activePill.scrollIntoView === 'function') {
                    window.requestAnimationFrame(function () {
                        activePill.scrollIntoView({ block: 'nearest', inline: 'center' });
                    });
                }

                // Build Full-Screen Mobile All-Options Grid Sheet
                optionsOverlay = document.createElement('div');
                optionsOverlay.className = 'hh-mobile-all-options-backdrop d-lg-none';
                optionsOverlay.addEventListener('click', closeAllOptionsSheet);

                optionsSheet = document.createElement('div');
                optionsSheet.id = 'hhMobileAllOptionsSheet';
                optionsSheet.className = 'hh-mobile-all-options-sheet d-lg-none' + (isFounderSidebar ? ' hh-sheet-dark' : '');
                optionsSheet.setAttribute('role', 'dialog');
                optionsSheet.setAttribute('aria-modal', 'true');
                optionsSheet.setAttribute('aria-label', 'All Dashboard Options');

                const sheetHeader = document.createElement('div');
                sheetHeader.className = 'hh-sheet-header';
                sheetHeader.innerHTML = '<div class="d-flex align-items-center gap-2"><i class="bi bi-grid-3x3-gap-fill text-primary"></i><span class="fw-bold">All Options (' + navLinksList.length + ')</span></div>';
                const closeSheetBtn = document.createElement('button');
                closeSheetBtn.type = 'button';
                closeSheetBtn.className = 'btn btn-sm btn-outline-secondary rounded-circle d-inline-flex align-items-center justify-content-center';
                closeSheetBtn.style.width = '34px';
                closeSheetBtn.style.height = '34px';
                closeSheetBtn.setAttribute('aria-label', 'Close All Options');
                closeSheetBtn.innerHTML = '<i class="bi bi-x-lg"></i>';
                closeSheetBtn.addEventListener('click', closeAllOptionsSheet);
                sheetHeader.appendChild(closeSheetBtn);
                optionsSheet.appendChild(sheetHeader);

                const sheetBody = document.createElement('div');
                sheetBody.className = 'hh-sheet-body';

                let currentGrid = null;
                function ensureGrid(titleText) {
                    if (titleText) {
                        const hdr = document.createElement('div');
                        hdr.className = 'hh-sheet-section-title';
                        hdr.textContent = titleText;
                        sheetBody.appendChild(hdr);
                    }
                    const g = document.createElement('div');
                    g.className = 'hh-sheet-grid';
                    sheetBody.appendChild(g);
                    currentGrid = g;
                }

                Array.from(navContainer.children).forEach(function (child) {
                    if (child.classList.contains('hh-nav-section-title') || child.classList.contains('fc-nav-header') || child.classList.contains('text-uppercase')) {
                        ensureGrid((child.textContent || '').trim());
                    } else if (child.tagName === 'A' && (child.classList.contains('hh-nav-link') || child.classList.contains('fc-nav-link'))) {
                        if (!currentGrid) ensureGrid('Navigation');
                        const tile = document.createElement('a');
                        tile.href = child.getAttribute('href') || '#';
                        tile.className = 'hh-sheet-tile' + (child.classList.contains('active') ? ' active' : '');
                        if (child.classList.contains('text-danger')) tile.classList.add('hh-sheet-tile-danger');

                        const tileIcon = child.querySelector('i');
                        if (tileIcon) tile.appendChild(tileIcon.cloneNode(true));

                        const badge = child.querySelector('.badge');
                        let txt = child.textContent || '';
                        if (badge) txt = txt.replace(badge.textContent || '', '');
                        const txtSpan = document.createElement('span');
                        txtSpan.className = 'hh-sheet-tile-label';
                        txtSpan.textContent = txt.trim();
                        tile.appendChild(txtSpan);

                        if (badge) {
                            const b2 = badge.cloneNode(true);
                            b2.classList.remove('ms-auto');
                            b2.classList.add('hh-sheet-tile-badge');
                            tile.appendChild(b2);
                        }
                        tile.addEventListener('click', closeAllOptionsSheet);
                        currentGrid.appendChild(tile);
                    } else if (child.querySelector && child.querySelector('a.btn')) {
                        // Preserve 1-tap Telegram link button inside Parent sheet cleanly
                        const specialBtn = child.querySelector('a.btn');
                        if (!currentGrid) ensureGrid('');
                        const wrapBtn = specialBtn.cloneNode(true);
                        wrapBtn.style.gridColumn = '1 / -1';
                        wrapBtn.addEventListener('click', closeAllOptionsSheet);
                        currentGrid.appendChild(wrapBtn);
                    }
                });

                optionsSheet.appendChild(sheetBody);

                if (footerLogout) {
                    const sheetFooter = document.createElement('div');
                    sheetFooter.className = 'hh-sheet-footer';
                    const signOutBtn = document.createElement('a');
                    signOutBtn.href = footerLogout.getAttribute('href') || '/logout';
                    signOutBtn.className = 'btn btn-danger w-100 fw-semibold d-flex align-items-center justify-content-center gap-2';
                    signOutBtn.innerHTML = '<i class="bi bi-box-arrow-right"></i> Sign Out';
                    sheetFooter.appendChild(signOutBtn);
                    optionsSheet.appendChild(sheetFooter);
                }

                document.body.appendChild(optionsOverlay);
                document.body.appendChild(optionsSheet);
            }
        }
    }

    // Attach Toggle Listeners: topbar hamburger opens left drawer, bottom-nav More/All opens crisp Full Grid Sheet
    const drawerBtns = document.querySelectorAll('#sidebarToggle, #hhMobileSidebarToggle');
    drawerBtns.forEach(function (btn) {
        btn.addEventListener('click', function () {
            if (!sidebar) return;
            closeAllOptionsSheet();
            if (sidebar.classList.contains('show')) {
                closeMobileSidebar();
            } else {
                openMobileSidebar();
            }
        });
    });

    const moreSheetBtns = document.querySelectorAll('.js-mobile-more-trigger');
    moreSheetBtns.forEach(function (btn) {
        btn.addEventListener('click', function () {
            if (optionsSheet && optionsSheet.classList.contains('show')) {
                closeAllOptionsSheet();
            } else if (optionsSheet) {
                openAllOptionsSheet();
            } else if (sidebar) {
                if (sidebar.classList.contains('show')) {
                    closeMobileSidebar();
                } else {
                    openMobileSidebar();
                }
            }
        });
    });

    // Swipe left to close mobile sidebar drawer
    if (sidebar) {
        let touchStartX = 0;
        sidebar.addEventListener('touchstart', function (e) {
            if (e.touches && e.touches.length === 1) {
                touchStartX = e.touches[0].clientX;
            }
        }, { passive: true });
        sidebar.addEventListener('touchend', function (e) {
            if (e.changedTouches && e.changedTouches.length === 1 && sidebar.classList.contains('show')) {
                if (touchStartX - e.changedTouches[0].clientX > 65) {
                    closeMobileSidebar();
                }
            }
        }, { passive: true });
    }

    // Automatically transform data tables into labeled mobile cards on smartphones
    document.querySelectorAll('table.hh-table:not(.no-mobile-cards), table.table-dark-custom:not(.no-mobile-cards)').forEach(function (tbl) {
        const headers = Array.from(tbl.querySelectorAll('thead th')).map(function (th) {
            return (th.textContent || '').trim();
        });
        if (!headers.length) return;
        tbl.classList.add('hh-mobile-card-table');
        tbl.querySelectorAll('tbody tr').forEach(function (row) {
            const cells = row.querySelectorAll('td');
            if (cells.length === 1 && cells[0].hasAttribute('colspan')) return;
            cells.forEach(function (td, idx) {
                if (!td.getAttribute('data-label') && headers[idx]) {
                    td.setAttribute('data-label', headers[idx]);
                }
            });
        });
    });

    // Keep focused inputs scrolled cleanly above virtual mobile keyboards
    if (window.innerWidth <= 991) {
        document.addEventListener('focusin', function (e) {
            const el = e.target;
            if (el && (el.tagName === 'INPUT' || el.tagName === 'TEXTAREA' || el.tagName === 'SELECT')) {
                window.setTimeout(function () {
                    if (typeof el.scrollIntoView === 'function') {
                        el.scrollIntoView({ block: 'center', behavior: 'smooth' });
                    }
                }, 260);
            }
        });
    }

    if (backdrop) {
        backdrop.addEventListener('click', closeMobileSidebar);
    }

    // Close drawer on navigation click (mobile)
    const navLinks = document.querySelectorAll('.hh-sidebar .hh-nav-link, .fc-sidebar .fc-nav-link');
    navLinks.forEach(function (link) {
        link.addEventListener('click', function () {
            if (window.innerWidth <= 991) {
                closeMobileSidebar();
            }
        });
    });

    // Close on Escape key
    document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') {
            if (optionsSheet && optionsSheet.classList.contains('show')) {
                closeAllOptionsSheet();
            }
            if (sidebar && sidebar.classList.contains('show')) {
                closeMobileSidebar();
            }
        }
    });

    // Live clock in topbar if present
    const clockEl = document.getElementById('liveClock');
    if (clockEl) {
        function updateClock() {
            const now = new Date();
            clockEl.textContent = now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
        }
        updateClock();
        setInterval(updateClock, 1000);
    }
});
