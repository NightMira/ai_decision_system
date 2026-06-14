// =============================================
// js/modules/ui.js — UI утилиты и взаимодействия
// =============================================

// js/modules/ui.js
import { authService } from './auth.js';

class UIManager {
    constructor() {
        this.elements = {};
        this.templates = {};
    }
    
    init() {
        this.cacheElements();
        this.initTemplates();
        this.setupNavigation();
        this.updateAuthUI();
    }
    
    cacheElements() {
        this.elements = {
            userInfo: $('#user-info'),
            navbar: $('.navbar'),
            logoutBtn: $('#logout-btn'),
            logoutAllBtn: $('#logout-all-btn'),
        };
    }

    initTemplates() {
        this.templates = {
            sessionItem: (session) => `
                <div class="session-item">
                    <div class="session-info">
                        <p><strong>Device:</strong> ${this.escapeHtml(session.device_info || 'Unknown')}</p>
                        <p><strong>IP:</strong> ${this.escapeHtml(session.ip_address || 'Unknown')}</p>
                        <p><strong>Active since:</strong> ${new Date(session.created_at).toLocaleString()}</p>
                    </div>
                </div>
            `,
            
            chatMessage: (chat) => `
                <div class="chat-message" data-id="${chat.id}">
                    <div class="message-header">
                        <strong>${this.escapeHtml(chat.user)}</strong>
                        <small>${new Date(chat.timestamp).toLocaleString()}</small>
                    </div>
                    <p>${this.escapeHtml(chat.message)}</p>
                </div>
            `,
            
            userProfile: (user) => `
                <div class="profile-details">
                    <p><strong>Username:</strong> ${this.escapeHtml(user.username)}</p>
                    <p><strong>Email:</strong> ${this.escapeHtml(user.email)}</p>
                    <p><strong>Bio:</strong> ${this.escapeHtml(user.bio || 'No bio')}</p>
                </div>
            `,
            
            errorMessage: (message) => `
                <div class="message error">
                    <span class="message-icon">⚠️</span>
                    <span>${this.escapeHtml(message)}</span>
                </div>
            `,
            
            successMessage: (message) => `
                <div class="message success">
                    <span class="message-icon">✅</span>
                    <span>${this.escapeHtml(message)}</span>
                </div>
            `,
        };
    }
    
    setupNavigation() {
        // Protect routes
        const publicRoutes = ['/login/', '/register/'];
        const currentPath = window.location.pathname;
        
        if (!publicRoutes.includes(currentPath) && !authService.isAuthenticated()) {
            window.location.href = '/login/';
        }
        
        // Redirect to chat if already authenticated on login/register
        if (publicRoutes.includes(currentPath) && authService.isAuthenticated()) {
            window.location.href = '/';
        }
        
        // Logout handlers
        $(document).on('click', '#logout-btn', async (e) => {
            e.preventDefault();
            await authService.logout();
        });
        
        $(document).on('click', '#logout-all-btn', async (e) => {
            e.preventDefault();
            if (confirm('Are you sure you want to logout from all devices?')) {
                await authService.logoutAll();
            }
        });
    }
    
    async updateAuthUI() {
        if (authService.isAuthenticated()) {
            try {
                const user = await authService.getProfile();
                this.elements.userInfo.html(`
                    Welcome, <strong>${this.escapeHtml(user.username)}</strong>!
                    <a href="/profile/" class="nav-link">Profile</a>
                    <a href="#" id="logout-btn" class="nav-link">Logout</a>
                `);
            } catch (error) {
                console.error('Failed to load user profile:', error);
                this.elements.userInfo.html(`
                    <a href="/login/" class="nav-link">Login</a>
                    <a href="/register/" class="nav-link">Register</a>
                `);
            }
        } else {
            this.elements.userInfo.html(`
                <a href="/login/" class="nav-link">Login</a>
                <a href="/register/" class="nav-link">Register</a>
            `);
        }
    }
    
    showMessage(element, message, type = 'error') {
        const template = type === 'success' ? 
            this.templates.successMessage : 
            this.templates.errorMessage;
        
        $(element).html(template(message));
        
        // Auto-hide after 5 seconds
        setTimeout(() => {
            $(element).fadeOut(500, function() {
                $(this).empty().show();
            });
        }, 5000);
    }
    
    renderSessions(container, sessions) {
        const html = sessions.map(session => 
            this.templates.sessionItem(session)
        ).join('');
        
        $(container).html(html || '<p>No active sessions</p>');
    }
    
    renderChats(container, chats) {
        const html = chats.map(chat => 
            this.templates.chatMessage(chat)
        ).join('');
        
        $(container).html(html || '<p>No messages</p>');
    }
    
    renderProfile(container, user) {
        $(container).html(this.templates.userProfile(user));
    }
    
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
    
    showLoading(element) {
        $(element).html('<div class="loading">Loading...</div>');
    }
    
    hideLoading(element) {
        $(element).find('.loading').remove();
    }
    
    confirmAction(message) {
        return confirm(message);
    }
    
    redirectTo(url) {
        window.location.href = url;
    }
}

export const ui = new UIManager();

// export function initUI() {
//     const textarea = document.getElementById("prompt-input");
//     const sendButton = document.getElementById("send-button");
//     const form = document.querySelector(".chat-form");
//     const inputContainer = document.querySelector(".input-container");
//     const messagesContainer = document.getElementById("messages");
//     const chatMain = document.querySelector(".chat-main");
    
//     let scrollBtn = null;
//     let ticking = false;
//     let isUserScrolling = false;
//     let scrollTimeout = null;
//     let observer = null;

//     // ==================== GLOBAL LOADER ====================
//     let currentLoader = null;

//     function showLoading(message = 'Загрузка чата...') {
//         if (currentLoader) return currentLoader;

//         currentLoader = document.createElement('div');
//         currentLoader.className = 'global-loader';
//         currentLoader.innerHTML = `
//             <div class="loader-spinner"></div>
//             <span class="loader-text">${message}</span>
//         `;
//         document.body.appendChild(currentLoader);
//         return currentLoader;
//     }

//     function hideLoading() {
//         if (currentLoader) {
//             currentLoader.style.opacity = '0';
//             setTimeout(() => {
//                 if (currentLoader) {
//                     currentLoader.remove();
//                     currentLoader = null;
//                 }
//             }, 300);
//         }
//     }

//     // ==================== Авторесайз textarea ====================
//     function autoResize() {
//         if (!textarea) return;
//         textarea.style.height = "auto";
//         textarea.style.height = Math.min(textarea.scrollHeight, 220) + "px";
//     }

//     function updateButtonState() {
//         if (!sendButton || !textarea) return;
//         sendButton.disabled = textarea.value.trim().length === 0;
//     }

//     // ==================== Кнопка "Вниз" ====================
//     function createScrollButton() {
//         if (scrollBtn) return scrollBtn;
        
//         scrollBtn = document.createElement("button");
//         scrollBtn.id = "scroll-to-bottom";
//         scrollBtn.innerHTML = `
//             <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3">
//                 <path d="M12 5v14M5 12l7 7 7-7"/>
//             </svg>
//         `;
//         scrollBtn.title = "Прокрутить вниз";
//         scrollBtn.addEventListener("click", () => scrollToBottom());
//         document.body.appendChild(scrollBtn);
//         return scrollBtn;
//     }

//     function updateScrollButton() {
//         if (!messagesContainer || !scrollBtn) return;

//         const distanceFromBottom = messagesContainer.scrollHeight - 
//                                   messagesContainer.scrollTop - 
//                                   messagesContainer.clientHeight;
        
//         const isNearBottom = distanceFromBottom <= 180;
//         const shouldShow = !isNearBottom && distanceFromBottom > 0;

//         scrollBtn.style.display = shouldShow ? "flex" : "none";
        
//         // Анимация появления
//         if (shouldShow && scrollBtn.style.opacity !== '1') {
//             scrollBtn.style.opacity = '0';
//             scrollBtn.style.transform = 'translateY(10px)';
//             setTimeout(() => {
//                 scrollBtn.style.opacity = '1';
//                 scrollBtn.style.transform = 'translateY(0)';
//             }, 10);
//         }
//     }

//     function onScroll() {
//         // Отмечаем что пользователь скроллит
//         isUserScrolling = true;
//         if (scrollTimeout) clearTimeout(scrollTimeout);
//         scrollTimeout = setTimeout(() => {
//             isUserScrolling = false;
//         }, 150);

//         if (!ticking) {
//             requestAnimationFrame(() => {
//                 updateScrollButton();
//                 ticking = false;
//             });
//             ticking = true;
//         }
//     }

//     function scrollToBottom(smooth = true) {
//         if (!messagesContainer) return;
        
//         // Отключаем отслеживание пользовательского скролла
//         isUserScrolling = false;
        
//         messagesContainer.scrollTo({
//             top: messagesContainer.scrollHeight,
//             behavior: smooth ? "smooth" : "auto"
//         });
        
//         // Скрываем кнопку после скролла
//         setTimeout(() => {
//             if (scrollBtn) scrollBtn.style.display = "none";
//         }, smooth ? 300 : 10);
//     }

//     // ==================== MutationObserver для новых сообщений ====================
//     function initMutationObserver() {
//         if (!messagesContainer || observer) return;
        
//         observer = new MutationObserver((mutations) => {
//             let shouldScroll = false;
            
//             for (const mutation of mutations) {
//                 if (mutation.type === 'childList' && mutation.addedNodes.length > 0) {
//                     // Проверяем, добавились ли новые сообщения
//                     const hasNewMessages = Array.from(mutation.addedNodes).some(
//                         node => node.nodeType === 1 && node.classList?.contains('message')
//                     );
                    
//                     if (hasNewMessages && !isUserScrolling) {
//                         shouldScroll = true;
//                         break;
//                     }
//                 }
//             }
            
//             if (shouldScroll) {
//                 setTimeout(() => scrollToBottom(true), 100);
//             }
            
//             // Обновляем состояние кнопки
//             updateScrollButton();
            
//             // Обновляем фон чата
//             updateChatBackground();
//         });
        
//         observer.observe(messagesContainer, {
//             childList: true,
//             subtree: true
//         });
//     }

//     // ==================== Обработчики формы ====================
//     function initFormHandlers() {
//         if (!textarea || !sendButton || !form) return;

//         textarea.addEventListener("input", () => {
//             autoResize();
//             updateButtonState();
//         });

//         textarea.addEventListener("keydown", (event) => {
//             if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
//                 event.preventDefault();
//                 if (!sendButton.disabled) {
//                     form.requestSubmit();
//                 }
//             }
//         });

//         form.addEventListener("submit", () => {
//             sendButton.disabled = true;
//             textarea.style.height = "auto";
            
//             // Показываем индикатор загрузки
//             showTypingIndicator();
//         });
        
//         // Восстанавливаем кнопку при ошибке
//         window.addEventListener('messageError', () => {
//             sendButton.disabled = false;
//             hideTypingIndicator();
//         });
//     }
    
//     // ==================== Индикатор печати ====================
//     function showTypingIndicator() {
//         let indicator = document.querySelector('.typing-indicator');
//         if (!indicator && messagesContainer) {
//             indicator = document.createElement('div');
//             indicator.className = 'message bot-message typing-indicator';
//             indicator.innerHTML = `
//                 <div class="message-content">
//                     <span class="dot"></span>
//                     <span class="dot"></span>
//                     <span class="dot"></span>
//                 </div>
//             `;
//             messagesContainer.appendChild(indicator);
//             scrollToBottom(true);
//         }
//     }
    
//     function hideTypingIndicator() {
//         const indicator = document.querySelector('.typing-indicator');
//         if (indicator) indicator.remove();
//     }

//     // ==================== Фокус по клику на контейнер ====================
//     function initInputFocus() {
//         if (!inputContainer || !textarea) return;

//         inputContainer.addEventListener('click', (e) => {
//             if (!e.target.closest('button')) {
//                 textarea.focus();
//             }
//         });

//         // Автофокус при загрузке
//         setTimeout(() => {
//             if (textarea && document.activeElement !== textarea) {
//                 textarea.focus();
//             }
//         }, 600);
//     }

//     // ==================== Фон чата ====================
//     function updateChatBackground() {
//         if (!chatMain) return;

//         const messages = document.querySelectorAll('.message');
//         const hasMessages = messages.length > 1; // Учитываем системное сообщение
        
//         if (hasMessages) {
//             chatMain.classList.remove('empty-chat');
//         } else {
//             chatMain.classList.add('empty-chat');
//         }
//     }

//     // ==================== Подсветка сообщения из URL ====================
//     function handleMessageHighlight() {
//         const urlParams = new URLSearchParams(window.location.search);
//         const messageId = urlParams.get('highlight');

//         if (!messageId) return;

//         const tryHighlight = (attempts = 0) => {
//             const messageEl = document.querySelector(`[data-message-id="${messageId}"]`);
            
//             if (messageEl) {
//                 messageEl.scrollIntoView({
//                     behavior: "smooth",
//                     block: "center"
//                 });

//                 messageEl.classList.add('message-highlight');
                
//                 setTimeout(() => {
//                     messageEl.classList.remove('message-highlight');
//                 }, 3000);
                
//                 // Очищаем URL от параметра highlight
//                 const url = new URL(window.location);
//                 url.searchParams.delete('highlight');
//                 window.history.replaceState({}, '', url);
//             } else if (attempts < 10) {
//                 // Повторяем попытку с увеличением задержки
//                 setTimeout(() => tryHighlight(attempts + 1), 500);
//             }
//         };
        
//         setTimeout(() => tryHighlight(), 300);
//     }

//     // ==================== Обработка изменения темы ====================
//     function initThemeObserver() {
//         // Обновляем фон чата при смене темы
//         window.addEventListener('themeChanged', () => {
//             updateChatBackground();
//         });
//     }

//     // ==================== ЗАГРУЗКА ЧАТА ====================
//     function initChatLoading() {
//         // Перехват кликов по чатам в боковой панели
//         document.addEventListener('click', (e) => {
//             const chatLink = e.target.closest('.chat-item-link');
//             if (!chatLink) return;

//             // Показываем loader перед переходом
//             showLoading('Загрузка чата...');
//         });

//         // Скрываем loader после полной загрузки страницы
//         window.addEventListener('load', () => {
//             setTimeout(hideLoading, 600);
//         });

//         // Также скрываем при AJAX-подобных переходах (если используете History API в будущем)
//     }

//     // ==================== Инициализация ====================
//     function init() {
//         createScrollButton();
//         initChatLoading();
        
//         if (messagesContainer) {
//             messagesContainer.addEventListener("scroll", onScroll, { passive: true });
//             initMutationObserver();
            
//             setTimeout(() => {
//                 updateScrollButton();
//                 scrollToBottom(false);
//                 handleMessageHighlight();
//                 updateChatBackground();
//             }, 100);
//         }

//         initFormHandlers();
//         initInputFocus();
//         initThemeObserver();
        
//         // Обработка resize окна
//         let resizeTimeout;
//         window.addEventListener('resize', () => {
//             clearTimeout(resizeTimeout);
//             resizeTimeout = setTimeout(() => {
//                 autoResize();
//                 updateScrollButton();
//             }, 200);
//         });
//     }

//     init();

//     // Публичное API
//     return {
//         scrollToBottom,
//         autoResize,
//         updateButtonState,
//         showTypingIndicator,
//         hideTypingIndicator
//     };
// }