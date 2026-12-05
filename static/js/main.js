/**
 * College Management System - Core Frontend Interactivity
 */

document.addEventListener('DOMContentLoaded', function () {
    // 1. Sidebar Toggle on Mobile & Tablet
    const sidebarToggleBtn = document.getElementById('sidebarToggle');
    const sidebar = document.getElementById('appSidebar');
    const overlay = document.getElementById('sidebarOverlay');

    if (sidebarToggleBtn && sidebar) {
        sidebarToggleBtn.addEventListener('click', function () {
            sidebar.classList.toggle('show');
            if (overlay) {
                overlay.classList.toggle('show');
            }
        });
    }

    if (overlay && sidebar) {
        overlay.addEventListener('click', function () {
            sidebar.classList.remove('show');
            overlay.classList.remove('show');
        });
    }

    // 2. Initialize Bootstrap Tooltips & Popovers
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // 3. Auto-dismiss flash messages after 5 seconds
    const autoDismissAlerts = document.querySelectorAll('.alert-dismissible');
    autoDismissAlerts.forEach(function (alertEl) {
        setTimeout(function () {
            const bsAlert = new bootstrap.Alert(alertEl);
            bsAlert.close();
        }, 6000);
    });

    // 4. "Select All" helper for Attendance & Batch actions
    const selectAllCheckboxes = document.querySelectorAll('[data-toggle-select-all]');
    selectAllCheckboxes.forEach(function (master) {
        master.addEventListener('change', function () {
            const targetSelector = master.getAttribute('data-toggle-select-all');
            const targets = document.querySelectorAll(targetSelector);
            targets.forEach(function (box) {
                box.checked = master.checked;
            });
        });
    });
});
