/* ProntoDesk theme switcher: common CSS + one colour palette. */
(function () {
    const stylesheet = document.getElementById('themeStylesheet');
    if (!stylesheet) return;

    function getSavedTheme() {
        const cookie = document.cookie.split('; ')
            .find(part => part.startsWith('prontodesk_theme='));
        return cookie && cookie.split('=')[1] === 'dark' ? 'dark' : 'light';
    }

    function saveTheme(theme) {
        document.cookie = 'prontodesk_theme=' + theme +
            '; Max-Age=31536000; Path=/; SameSite=Lax';
    }

    function setTheme(theme) {
        // URLs come from Flask, not hardcoded paths.
        stylesheet.href = theme === 'dark'
            ? stylesheet.dataset.darkUrl
            : stylesheet.dataset.lightUrl;
        document.documentElement.style.colorScheme = theme;

        const toggle = document.getElementById('themeToggle');
        const icon = document.getElementById('themeIcon');
        const label = document.getElementById('themeLabel');
        if (toggle && icon && label) {
            const isDark = theme === 'dark';
            icon.textContent = isDark ? '☀' : '☾';
            label.textContent = isDark ? 'Light mode' : 'Dark mode';
            toggle.setAttribute('aria-label', isDark
                ? 'Switch to light mode' : 'Switch to dark mode');
            toggle.setAttribute('title', isDark
                ? 'Switch to light mode' : 'Switch to dark mode');
            toggle.setAttribute('aria-pressed', String(isDark));
        }
    }

    // Apply the saved preference immediately, before the page renders.
    let currentTheme = getSavedTheme();
    setTheme(currentTheme);

    document.addEventListener('DOMContentLoaded', function () {
        setTheme(currentTheme); // Refresh the toggle label after navbar loads.
        const toggle = document.getElementById('themeToggle');
        if (!toggle) return;
        toggle.addEventListener('click', function () {
            currentTheme = currentTheme === 'dark' ? 'light' : 'dark';
            setTheme(currentTheme);
            saveTheme(currentTheme);
        });
    });
})();
