/**
 * College Management System - Browser History Back / Forward Navigation
 * Tracks session navigation depth, supports Alt+Left / Alt+Right shortcuts,
 * and integrates history.pushState / popstate for in-page tabs.
 */
(function () {
    'use strict';

    const STORAGE_LAST_IDX = 'bcet_cms_nav_last_idx';
    const STORAGE_MAX_IDX = 'bcet_cms_nav_max_idx';

    let currentIdx = 0;
    let maxIdx = 0;
    let isRestoringPopState = false;

    function getNavButtons() {
        return {
            backBtn: document.getElementById('navBackBtn'),
            forwardBtn: document.getElementById('navForwardBtn'),
        };
    }

    function hideTooltip(el) {
        if (!el || typeof bootstrap === 'undefined' || !bootstrap.Tooltip) return;
        const tip = bootstrap.Tooltip.getInstance(el);
        if (tip) {
            tip.hide();
        }
    }

    function initTooltips() {
        if (typeof bootstrap === 'undefined' || !bootstrap.Tooltip) return;
        const { backBtn, forwardBtn } = getNavButtons();
        [backBtn, forwardBtn].forEach(function (btn) {
            if (btn && !bootstrap.Tooltip.getInstance(btn)) {
                new bootstrap.Tooltip(btn, { trigger: 'hover focus' });
            }
        });
    }

    function updateButtonStates() {
        const { backBtn, forwardBtn } = getNavButtons();
        const canGoBack = currentIdx > 0;
        const canGoForward = currentIdx < maxIdx;

        if (backBtn) {
            backBtn.disabled = !canGoBack;
            backBtn.classList.toggle('is-disabled', !canGoBack);
            backBtn.setAttribute('aria-disabled', String(!canGoBack));
            if (!canGoBack) hideTooltip(backBtn);
        }

        if (forwardBtn) {
            forwardBtn.disabled = !canGoForward;
            forwardBtn.classList.toggle('is-disabled', !canGoForward);
            forwardBtn.setAttribute('aria-disabled', String(!canGoForward));
            if (!canGoForward) hideTooltip(forwardBtn);
        }
    }

    function persistIndices() {
        try {
            sessionStorage.setItem(STORAGE_LAST_IDX, String(currentIdx));
            sessionStorage.setItem(STORAGE_MAX_IDX, String(maxIdx));
        } catch (e) {
            // Ignore storage quota / privacy mode errors
        }
    }

    function syncInitialHistoryState() {
        const state = window.history.state || {};
        let storedLast = null;
        let storedMax = null;

        try {
            storedLast = sessionStorage.getItem(STORAGE_LAST_IDX);
            storedMax = sessionStorage.getItem(STORAGE_MAX_IDX);
        } catch (e) {
            storedLast = null;
            storedMax = null;
        }

        if (typeof state.navIdx === 'number') {
            // Returning via Back/Forward or reloading a tracked page
            currentIdx = state.navIdx;
            const parsedMax = parseInt(storedMax || String(currentIdx), 10);
            maxIdx = (!isNaN(parsedMax) && parsedMax >= currentIdx) ? parsedMax : currentIdx;
        } else {
            // Brand new page navigation
            if (storedLast === null) {
                currentIdx = 0;
                maxIdx = 0;
            } else {
                const parsedLast = parseInt(storedLast, 10);
                currentIdx = (!isNaN(parsedLast) ? parsedLast : 0) + 1;
                maxIdx = currentIdx;
            }
            try {
                window.history.replaceState(
                    Object.assign({}, state, { navIdx: currentIdx }),
                    '',
                    window.location.href
                );
            } catch (e) {
                // Ignore replaceState failures
            }
        }

        persistIndices();
        updateButtonStates();
    }

    function goBack() {
        const { backBtn } = getNavButtons();
        if (backBtn && backBtn.disabled) return;
        hideTooltip(backBtn);
        window.history.back();
    }

    function goForward() {
        const { forwardBtn } = getNavButtons();
        if (forwardBtn && forwardBtn.disabled) return;
        hideTooltip(forwardBtn);
        window.history.forward();
    }

    /**
     * Push an in-page tab transition into browser history so Back/Forward switch tabs.
     * @param {Object} tabInfo - e.g. { type: 'register-role', value: 'TEACHER' }
     * @param {string} [targetUrl] - Optional updated URL query/hash
     */
    function pushTabState(tabInfo, targetUrl) {
        if (isRestoringPopState) return;
        const currentState = window.history.state || {};
        if (currentState.cmsTab &&
            currentState.cmsTab.type === tabInfo.type &&
            currentState.cmsTab.value === tabInfo.value &&
            currentState.cmsTab.selector === tabInfo.selector) {
            return;
        }

        currentIdx += 1;
        maxIdx = currentIdx;
        persistIndices();

        try {
            window.history.pushState(
                Object.assign({}, currentState, { navIdx: currentIdx, cmsTab: tabInfo }),
                '',
                targetUrl || window.location.href
            );
        } catch (e) {
            // Ignore pushState errors
        }
        updateButtonStates();
    }

    /**
     * Record initial tab state onto the current history entry without adding a duplicate step.
     */
    function replaceTabState(tabInfo) {
        const currentState = window.history.state || {};
        if (typeof currentState.navIdx !== 'number') {
            currentState.navIdx = currentIdx;
        }
        try {
            window.history.replaceState(
                Object.assign({}, currentState, { cmsTab: tabInfo }),
                '',
                window.location.href
            );
        } catch (e) {
            // Ignore replaceState errors
        }
    }

    function restoreTabFromState(cmsTab) {
        if (!cmsTab || !cmsTab.type) return;
        isRestoringPopState = true;
        try {
            if (cmsTab.type === 'register-role' && typeof window.switchRole === 'function') {
                window.switchRole(cmsTab.value, true);
            } else if (cmsTab.type === 'setpass-role' && typeof window.selectSetPassRole === 'function') {
                window.selectSetPassRole(cmsTab.value, true);
            } else if (cmsTab.type === 'login-filter' && typeof window.filterSections === 'function') {
                window.filterSections(cmsTab.value, true);
            } else if (cmsTab.type === 'bs-tab' && cmsTab.selector && typeof bootstrap !== 'undefined' && bootstrap.Tab) {
                const trigger = document.querySelector(cmsTab.selector);
                if (trigger) {
                    bootstrap.Tab.getOrCreateInstance(trigger).show();
                }
            }
        } finally {
            setTimeout(function () {
                isRestoringPopState = false;
            }, 0);
        }
    }

    function bindBootstrapTabs() {
        document.addEventListener('shown.bs.tab', function (event) {
            if (isRestoringPopState) return;
            const trigger = event.target;
            if (!trigger) return;
            const targetAttr = trigger.getAttribute('data-bs-target') || trigger.getAttribute('href');
            if (!targetAttr) return;
            const safeTarget = targetAttr.replace(/\\/g, '\\\\').replace(/"/g, '\\"');
            const selector = trigger.id
                ? '#' + CSS.escape(trigger.id)
                : '[data-bs-target="' + safeTarget + '"], a[href="' + safeTarget + '"]';
            pushTabState({ type: 'bs-tab', selector: selector }, targetAttr.startsWith('#') ? targetAttr : undefined);
        });
    }

    // Expose helper globally for custom inline tab functions
    window.CMSHistory = {
        pushTabState: pushTabState,
        replaceTabState: replaceTabState,
        isRestoring: function () { return isRestoringPopState; }
    };

    document.addEventListener('DOMContentLoaded', function () {
        syncInitialHistoryState();
        initTooltips();
        bindBootstrapTabs();

        const { backBtn, forwardBtn } = getNavButtons();
        if (backBtn) {
            backBtn.addEventListener('click', goBack);
        }
        if (forwardBtn) {
            forwardBtn.addEventListener('click', goForward);
        }
    });

    window.addEventListener('pageshow', function () {
        syncInitialHistoryState();
    });

    window.addEventListener('popstate', function (event) {
        const state = event.state || {};
        if (typeof state.navIdx === 'number') {
            currentIdx = state.navIdx;
        } else {
            currentIdx = Math.max(0, currentIdx - 1);
        }

        let storedMax = maxIdx;
        try {
            const rawMax = sessionStorage.getItem(STORAGE_MAX_IDX);
            if (rawMax !== null) {
                const parsed = parseInt(rawMax, 10);
                if (!isNaN(parsed)) storedMax = parsed;
            }
        } catch (e) {}
        maxIdx = Math.max(storedMax, currentIdx);

        persistIndices();
        updateButtonStates();

        if (state.cmsTab) {
            restoreTabFromState(state.cmsTab);
        }
    });

    document.addEventListener('keydown', function (event) {
        if (!event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
        if (event.key === 'ArrowLeft') {
            event.preventDefault();
            goBack();
        } else if (event.key === 'ArrowRight') {
            event.preventDefault();
            goForward();
        }
    });
})();
