/**
 * HOSTELHIVE DASHBOARD & RESPONSIVE MOBILE DRAWER
 */

document.addEventListener('DOMContentLoaded', function () {
    const sidebar = document.querySelector('.hh-sidebar');
    const topbarLeft = document.querySelector('.hh-topbar-left');
    
    // Create Backdrop if not present
    let backdrop = document.querySelector('.hh-sidebar-backdrop');
    if (!backdrop && sidebar) {
        backdrop = document.createElement('div');
        backdrop.className = 'hh-sidebar-backdrop';
        document.body.appendChild(backdrop);
    }

    // Automatically inject mobile hamburger menu button into topbar if missing
    if (topbarLeft && sidebar && !document.getElementById('hhMobileSidebarToggle')) {
        const mobileToggle = document.createElement('button');
        mobileToggle.type = 'button';
        mobileToggle.id = 'hhMobileSidebarToggle';
        mobileToggle.className = 'btn btn-sm btn-light border d-lg-none me-2 d-inline-flex align-items-center justify-content-center';
        mobileToggle.style.width = '36px';
        mobileToggle.style.height = '36px';
        mobileToggle.setAttribute('aria-label', 'Toggle Navigation Menu');
        mobileToggle.innerHTML = '<i class="bi bi-list fs-5 text-dark"></i>';
        topbarLeft.prepend(mobileToggle);
    }

    // Also add a close button inside sidebar header on mobile
    const sidebarBrand = document.querySelector('.hh-sidebar-brand');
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

    // Attach Toggle Listeners
    const toggleBtn = document.getElementById('sidebarToggle') || document.getElementById('hhMobileSidebarToggle');
    if (toggleBtn) {
        toggleBtn.addEventListener('click', function () {
            if (sidebar.classList.contains('show')) {
                closeMobileSidebar();
            } else {
                openMobileSidebar();
            }
        });
    }

    if (backdrop) {
        backdrop.addEventListener('click', closeMobileSidebar);
    }

    // Close drawer on navigation click (mobile)
    const navLinks = document.querySelectorAll('.hh-sidebar .hh-nav-link');
    navLinks.forEach(function (link) {
        link.addEventListener('click', function () {
            if (window.innerWidth <= 991) {
                closeMobileSidebar();
            }
        });
    });

    // Close on Escape key
    document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape' && sidebar && sidebar.classList.contains('show')) {
            closeMobileSidebar();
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
