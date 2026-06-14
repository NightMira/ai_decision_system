// =============================================
// js/modules/theme.js — Управление темами интерфейса
// =============================================

export function initTheme() {
    const html = document.documentElement;
    const validThemes = ['system', 'standard', 'premium', 'dark', 'light'];
    const API_BASE_URL = '/api/v1';
    
    // Кэш для предотвращения частых запросов
    let lastFetchTime = 0;
    let cachedTheme = null;
    const CACHE_TTL = 60000; // 1 минута

    function isValidTheme(theme) {
        return validThemes.includes(theme);
    }

    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }

    async function loadUserThemeFromDB(forceRefresh = false) {
        // Проверяем кэш
        const now = Date.now();
        if (!forceRefresh && cachedTheme && (now - lastFetchTime) < CACHE_TTL) {
            console.log('[Theme] Using cached theme:', cachedTheme);
            return cachedTheme;
        }
        
        try {
            const response = await fetch(`${API_BASE_URL}/user/theme/`, {
                method: 'GET',
                headers: {
                    'Content-Type': 'application/json',
                },
                credentials: 'same-origin'
            });

            if (response.ok) {
                const data = await response.json();
                if (data.status === 'success' && data.data && data.data.theme && isValidTheme(data.data.theme)) {
                    // Обновляем кэш
                    cachedTheme = data.data.theme;
                    lastFetchTime = now;
                    return data.data.theme;
                }
            } else if (response.status === 401) {
                console.warn('[Theme] User not authenticated, using localStorage');
                return null;
            } else {
                const error = await response.json();
                console.warn('[Theme] API error:', error.message);
            }
        } catch (error) {
            console.warn('[Theme] Failed to load theme from DB:', error);
        }
        return null;
    }

    async function saveUserThemeToDB(theme) {
        if (!theme || !isValidTheme(theme)) return false;
        
        try {
            const csrftoken = getCookie('csrftoken');
            
            // Оптимистичное обновление кэша
            cachedTheme = theme;
            lastFetchTime = Date.now();
            
            const response = await fetch(`${API_BASE_URL}/user/theme/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrftoken,
                },
                body: JSON.stringify({ theme: theme }),
                credentials: 'same-origin'
            });
            
            const data = await response.json();
            
            if (response.ok && data.status === 'success') {
                console.log(`[Theme] Theme "${theme}" saved to DB`);
                
                // Диспатчим событие для других компонентов
                window.dispatchEvent(new CustomEvent('themeChanged', { detail: { theme } }));
                
                return true;
            } else {
                console.warn('[Theme] Failed to save theme:', data.message);
                // Откатываем кэш при ошибке
                cachedTheme = null;
                return false;
            }
        } catch (error) {
            console.warn('[Theme] Failed to save theme to DB:', error);
            cachedTheme = null;
            return false;
        }
    }

    function applyTheme(theme, skipSaveToDB = false) {
        if (!theme || !isValidTheme(theme)) {
            console.warn(`[Theme] Invalid theme "${theme}", fallback to "standard"`);
            theme = 'standard';
        }

        html.style.transition = 'all 0.45s cubic-bezier(0.4, 0, 0.2, 1)';
        html.setAttribute('data-theme', theme);
        localStorage.setItem('theme', theme);

        if (!skipSaveToDB) {
            // Не ждём сохранения, чтобы не блокировать UI
            saveUserThemeToDB(theme).catch(console.warn);
        }

        setTimeout(() => {
            html.style.transition = '';
        }, 500);
    }

    // Слушаем изменения темы в других вкладках
    window.addEventListener('storage', (e) => {
        if (e.key === 'theme' && e.newValue && isValidTheme(e.newValue)) {
            const currentTheme = localStorage.getItem('theme');
            if (currentTheme !== e.newValue) {
                console.log('[Theme] Theme changed in another tab:', e.newValue);
                applyTheme(e.newValue, true);
            }
        }
    });

    async function init() {
        let finalTheme = null;
        
        // Пытаемся загрузить тему из БД
        const dbTheme = await loadUserThemeFromDB();
        
        if (dbTheme) {
            finalTheme = dbTheme;
            localStorage.setItem('theme', finalTheme);
        } else {
            let savedTheme = localStorage.getItem('theme');
            if (!savedTheme || !isValidTheme(savedTheme)) {
                savedTheme = 'standard';
            }
            finalTheme = savedTheme;
        }
        
        applyTheme(finalTheme, true);
        
        // Синхронизируем с формой настроек
        const themeRadios = document.querySelectorAll('input[name="theme"]');
        if (themeRadios.length > 0) {
            themeRadios.forEach(radio => {
                if (radio.value === finalTheme) {
                    radio.checked = true;
                }
            });
        }
        
        // Если тема "system", слушаем изменения системной темы
        if (finalTheme === 'system') {
            window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', (e) => {
                const currentTheme = localStorage.getItem('theme');
                if (currentTheme === 'system') {
                    // Применяем системную тему без сохранения в БД
                    const systemTheme = e.matches ? 'dark' : 'light';
                    html.setAttribute('data-theme', systemTheme);
                }
            });
        }
    }

    // Запускаем инициализацию
    init();

    // Публичный API
    return {
        applyTheme: (theme) => applyTheme(theme, false),
        loadUserThemeFromDB,
        saveUserThemeToDB,
        getCurrentTheme: () => localStorage.getItem('theme') || 'standard',
        refreshFromDB: () => loadUserThemeFromDB(true),
        API_BASE_URL
    };
}