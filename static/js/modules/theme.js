// =============================================
// modules/theme.js — Управление темами интерфейса
// =============================================

export function initTheme() {

    const html = document.documentElement;

    // Разрешённые темы
    const validThemes = ['system', 'standard', 'premium', 'dark', 'light'];

    function isValidTheme(theme) {
        return validThemes.includes(theme);
    }

    function applyTheme(theme) {
        if (!theme || !isValidTheme(theme)) {
            console.warn(`[Theme] Invalid theme "${theme}", fallback to "standard"`);
            theme = 'standard';
        }

        html.style.transition = 'all 0.45s cubic-bezier(0.4, 0, 0.2, 1)';
        html.setAttribute('data-theme', theme);
        localStorage.setItem('theme', theme);

        setTimeout(() => {
            html.style.transition = '';
        }, 500);
    }

    function init() {
        let savedTheme = localStorage.getItem('theme');

        // Если темы нет или она невалидна — ставим standard
        if (!savedTheme || !isValidTheme(savedTheme)) {
            savedTheme = 'standard';
        }

        applyTheme(savedTheme);

        // ==================== Обработка выбора темы на странице настроек ====================
        const themeRadios = document.querySelectorAll('input[name="theme"]');
        
        themeRadios.forEach(radio => {
            radio.addEventListener('change', () => {
                applyTheme(radio.value);
            });
        });

        // Реакция на изменение системной темы
        window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => {
            if (localStorage.getItem('theme') === 'system') {
                applyTheme('system');
            }
        });
    }

    init();

    // Публичный API
    return {
        applyTheme
    };
}