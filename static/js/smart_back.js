/*
Source / AI Citation
Description: Smart back button navigation that skips edit/form pages
AI Use: Claude Code on 12/8/2024
Prompt Summary: Asked how to intelligently discern the page we're attempting to go back to
*/

function trackBackLocation() {
    const currentUrl = window.location.href;
    if (!currentUrl.includes('/edit/') && !currentUrl.includes('/update/') && !currentUrl.includes('/form/')) {
        sessionStorage.setItem('safeBackUrl', currentUrl);
    }
}

function handleSmartBack(fallbackUrl) {
    const safeBackUrl = sessionStorage.getItem('safeBackUrl');

    if (safeBackUrl) {
        window.location.href = safeBackUrl;
    } else {
        window.location.href = fallbackUrl;
    }
}

document.addEventListener('DOMContentLoaded', function () {
    const currentPath = window.location.pathname;

    // Detail pages have numeric IDs in the path like /pickups/5/ or /messages/dm/123/
    const hasNumericId = /\/\d+\/?$/.test(currentPath);

    if (!hasNumericId && (currentPath.includes('/list') || currentPath.endsWith('/messages/') || currentPath.includes('/my-pickups') || currentPath.includes('/dashboard') || currentPath.includes('/admin'))) {
        trackBackLocation();
    }
});
