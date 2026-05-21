const STORAGE_KEY = "theme";

function getSavedTheme() {
    return localStorage.getItem(STORAGE_KEY) || "system";
}

function getResolvedTheme(theme) {
    if (theme === "system") {
        return window.matchMedia("(prefers-color-scheme: dark)").matches
            ? "dark"
            : "light";
    }

    return theme;
}

function applyTheme(theme) {
    const resolvedTheme = getResolvedTheme(theme);

    // Класс на body используется для CSS-переменных и вариантов оформления
    document.body.classList.remove(
        "theme-light",
        "theme-dark",
        "theme-system"
    );

    document.body.classList.add(`theme-${theme}`);

    // Атрибут на html можно использовать в дальнейшем
    document.documentElement.setAttribute(
        "data-theme",
        resolvedTheme
    );
}

function setTheme(theme) {
    localStorage.setItem(STORAGE_KEY, theme);
    applyTheme(theme);
}

document.addEventListener("DOMContentLoaded", () => {
    const savedTheme = getSavedTheme();

    applyTheme(savedTheme);

    // Если тема "system", автоматически реагируем на изменение темы ОС
    const mediaQuery = window.matchMedia(
        "(prefers-color-scheme: dark)"
    );

    mediaQuery.addEventListener("change", () => {
        if (getSavedTheme() === "system") {
            applyTheme("system");
        }
    });
});

// Глобальная функция для использования в будущем
window.setAppTheme = setTheme;