// =============================================
// js/main.js — Главный файл приложения
// =============================================

// import { initAuth, login, getCurrentUser, authFetch, logout, setTokens, getAccessToken, isAuthenticated } from './modules/auth.js';
// import { loadChats, loadSidebarProfile, initChatManagement } from './modules/chat-management.js';
// import { loadMessages } from './modules/messages-renderer.js';
// import { initUI } from './modules/ui.js';
// import { initMarkdown } from './modules/markdown.js';
// import { initSidebar } from './modules/sidebar.js';
// import { initTheme } from './modules/theme.js';
// import { initCopy } from './modules/copy.js';
// import { initGlobalSearch } from './modules/search.js';
// import { initMessageActions } from './modules/message-actions.js';
// js/main.js
import { CONFIG } from './modules/config.js';
import { TokenStorage, UserStorage } from './modules/storage.js';
import { api } from './modules/api.js';
import { authService } from './modules/auth.js';
import { ui } from './modules/ui.js';
import { chatService } from './modules/chat.js';

class App {
    static init() {
        console.log('Initializing ChatApp...');
        
        // Initialize UI
        ui.init();
        
        // Start token refresh if authenticated
        if (authService.isAuthenticated()) {
            authService.startTokenRefreshTimer();
        }
        
        // Handle page unload
        window.addEventListener('beforeunload', () => {
            chatService.stopPolling();
            authService.stopTokenRefreshTimer();
        });
        
        // Handle storage events (for multi-tab support)
        window.addEventListener('storage', (e) => {
            if (e.key === CONFIG.STORAGE_KEYS.ACCESS_TOKEN && !e.newValue) {
                // Token was removed in another tab
                window.location.href = '/login/';
            }
        });
        
        console.log('ChatApp initialized successfully');
    }
}

// Initialize app when DOM is ready
$(document).ready(() => {
    App.init();
});

// Export for use in other modules if needed
export { App, CONFIG, api, authService, ui, chatService };

// document.addEventListener("DOMContentLoaded", () => {
//     console.log("%c🚀 MirGame AI DSS initialized", "color: #8a2be2; font-weight: bold;");

//     initAuth().then(user => {
//         if (user) {
//             // Пользователь аутентифицирован — загружаем данные
//             loadChats();
//             loadSidebarProfile();
//         }
//     });
//     const themeManager = initTheme();

//     const urlParams = new URLSearchParams(window.location.search);
//     const chatId = urlParams.get('chat');
//     if (chatId) {
//         loadMessages(chatId);
//         const chatIdInput = document.getElementById('chat-id-input');
//         if (chatIdInput) chatIdInput.value = chatId;
//     }

//     // ==================== ЛОГИН ====================
//     // const loginForm = document.getElementById('login-form');
//     // if (loginForm) {
//     //     loginForm.addEventListener('submit', async (e) => {
//     //         e.preventDefault();
            
//     //         const submitBtn = loginForm.querySelector('button[type="submit"]');
//     //         const errorDiv = document.getElementById('login-error');
//     //         const username = document.getElementById('username')?.value?.trim();
//     //         const password = document.getElementById('password')?.value;
            
//     //         // Скрыть предыдущую ошибку
//     //         if (errorDiv) errorDiv.style.display = 'none';
            
//     //         if (!username || !password) {
//     //             showError('Введите логин и пароль');
//     //             return;
//     //         }
            
//     //         // Блокируем форму
//     //         if (submitBtn) {
//     //             submitBtn.disabled = true;
//     //             submitBtn.textContent = 'Вход...';
//     //         }
            
//     //         try {
//     //             await login(username, password);
                
//     //             // Успех — редирект
//     //             window.location.href = '/';
                
//     //         } catch (error) {
//     //             showError(error.message || 'Ошибка входа');
                
//     //             if (submitBtn) {
//     //                 submitBtn.disabled = false;
//     //                 submitBtn.textContent = 'Войти';
//     //             }
//     //         }
//     //     });
        
//     //     function showError(message) {
//     //         const errorDiv = document.getElementById('login-error');
//     //         if (errorDiv) {
//     //             errorDiv.textContent = message;
//     //             errorDiv.style.display = 'block';
//     //         }
//     //     }
//     // }
    
//     // ==================== ВЫХОД ====================
//     // document.addEventListener('click', async (e) => {
//     //     if (e.target.matches('#logout-btn, [data-action="logout"]')) {
//     //         e.preventDefault();
//     //         await logout();
//     //     }
//     // });
    
//     // ==================== ТЕМА ====================
//     setTimeout(() => {
//         const themeRadios = document.querySelectorAll('input[name="theme"]');
//         if (themeRadios.length > 0) {
//             const themeChangeHandler = () => {
//                 if (this.checked) {
//                     themeManager.applyTheme(this.value);
//                     showNotification('Тема изменена', 'success');
//                 }
//             };
//             themeRadios.forEach(radio => {
//                 radio.removeEventListener('change', themeChangeHandler);
//                 radio.addEventListener('change', themeChangeHandler);
//             });
//         }
//     }, 100);
    
//     // ==================== МОДУЛИ ====================
//     initSidebar();
//     initUI();
//     initMarkdown();
//     initCopy();
//     // initGlobalSearch();
//     initChatManagement();
//     initMessageActions();
// });

// // ==================== ГЛОБАЛЬНЫЕ УТИЛИТЫ ====================
// window.showNotification = showNotification;

// function showNotification(message, type) {
//     const toastContainer = document.getElementById('toast-container') || (() => {
//         const c = document.createElement('div');
//         c.id = 'toast-container';
//         document.body.appendChild(c);
//         return c;
//     })();

//     const toast = document.createElement('div');
//     toast.className = `toast toast-${type}`;
//     toast.innerHTML = `<span>${escapeHtml(message)}</span><button class="toast-close">✕</button>`;
//     toastContainer.appendChild(toast);
    
//     toast.querySelector('.toast-close')?.addEventListener('click', () => {
//         toast.style.opacity = '0';
//         setTimeout(() => toast.remove(), 300);
//     });
    
//     setTimeout(() => {
//         if (toast.parentNode) {
//             toast.style.opacity = '0';
//             setTimeout(() => toast.remove(), 300);
//         }
//     }, 3000);
// }

// function escapeHtml(text) {
//     if (!text) return '';
//     const div = document.createElement('div');
//     div.textContent = text;
//     return div.innerHTML;
// }