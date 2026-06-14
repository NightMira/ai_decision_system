// js/modules/chat-management.js
// =============================================
// Управление чатами через API v1 (httpOnly куки)
// =============================================

import { authFetch, getCurrentUser, isAuthenticated } from './auth.js';

const API_BASE = '/api/v1';

// ==================== ЗАГРУЗКА СПИСКА ЧАТОВ ====================
export async function loadChats() {
    const chatListContainer = document.getElementById('chat-list-container');
    if (!chatListContainer) return;

    // Проверяем аутентификацию
    if (!isAuthenticated()) {
        chatListContainer.innerHTML = `
            <div class="empty-chats">
                <p>Войдите в систему</p>
                <p><a href="/login/" class="primary-btn">Войти</a></p>
            </div>
        `;
        return;
    }

    try {
        // authFetch автоматически добавляет credentials: 'include'
        const response = await authFetch(`${API_BASE}/chats/`);
        
        if (!response.ok) {
            if (response.status === 401) {
                // Редирект на логин (authFetch сам обработает)
                return;
            }
            throw new Error('Failed to load chats');
        }

        const data = await response.json();
        
        // API возвращает { results: [...] } с пагинацией DRF
        const chats = data.results || data.data || data;

        if (!chats || chats.length === 0) {
            chatListContainer.innerHTML = `
                <div class="empty-chats">
                    <p>У вас пока нет чатов</p>
                    <p>Создайте первый чат, чтобы начать</p>
                </div>
            `;
            return;
        }

        chatListContainer.innerHTML = chats.map(chat => `
            <div class="chat-item ${chat.is_pinned ? 'pinned' : ''}" data-chat-id="${chat.id}">
                <a href="/?chat=${chat.id}" class="chat-item-link">
                    <span class="chat-item-title">${escapeHtml(chat.title || chat.name || 'Чат')}</span>
                    ${chat.last_message ? `
                        <span class="chat-item-preview">${escapeHtml(chat.last_message.text?.substring(0, 50) || '')}</span>
                    ` : ''}
                </a>
                <div class="chat-item-actions">
                    <button class="chat-action-btn rename-btn" title="Переименовать" data-action="rename">✏️</button>
                    <button class="chat-action-btn delete-btn" title="Удалить" data-action="delete">🗑️</button>
                </div>
            </div>
        `).join('');

    } catch (error) {
        console.error('Failed to load chats:', error);
        chatListContainer.innerHTML = '<div class="error-chats">Ошибка загрузки чатов</div>';
    }
}

// ==================== ЗАГРУЗКА ПРОФИЛЯ В САЙДБАРЕ ====================
export async function loadSidebarProfile() {
    const profileContainer = document.getElementById('sidebar-profile-container');
    if (!profileContainer) return;

    try {
        const user = await getCurrentUser();
        
        if (!user) {
            // Не авторизован
            profileContainer.innerHTML = `
                <a href="/login/" class="profile-link">
                    <div class="profile-info">
                        <div class="profile-name">Гость</div>
                        <div class="profile-username">Войдите в аккаунт</div>
                    </div>
                </a>
            `;
            return;
        }

        const username = user.username;
        const fullName = user.first_name 
            ? `${user.first_name} ${user.last_name || ''}`.trim() 
            : username;
        const avatarUrl = user.avatar_url || 
            `https://ui-avatars.com/api/?name=${encodeURIComponent(username)}&background=8a2be2&color=fff`;

        profileContainer.innerHTML = `
            <a href="/profile/" class="profile-link">
                <img src="${avatarUrl}" alt="Аватар" class="profile-avatar">
                <div class="profile-info">
                    <div class="profile-name">${escapeHtml(fullName)}</div>
                    <div class="profile-username">@${escapeHtml(username)}</div>
                </div>
            </a>
        `;

    } catch (error) {
        console.error('Failed to load profile:', error);
        profileContainer.innerHTML = `
            <a href="/login/" class="profile-link">
                <div class="profile-info">
                    <div class="profile-name">Войти</div>
                </div>
            </a>
        `;
    }
}

// ==================== СОЗДАНИЕ НОВОГО ЧАТА ====================
export async function createNewChat() {
    try {
        const response = await authFetch(`${API_BASE}/chats/`, {
            method: 'POST',
            body: JSON.stringify({ 
                title: 'Новый чат',
                name: 'Новый чат',  // На случай, если API ожидает name
            }),
        });

        if (response.ok) {
            const data = await response.json();
            const chatId = data.id || data.data?.id;
            if (chatId) {
                window.location.href = `/?chat=${chatId}`;
            } else {
                // Просто перезагружаем список
                await loadChats();
                showNotification('Чат создан', 'success');
            }
        } else {
            const error = await response.json().catch(() => ({}));
            throw new Error(error.error || error.detail || 'Не удалось создать чат');
        }
    } catch (error) {
        console.error('Failed to create chat:', error);
        showNotification(error.message || 'Не удалось создать чат', 'error');
    }
}

// ==================== ПЕРЕИМЕНОВАНИЕ ====================
async function renameChat(chatId, chatItem) {
    const currentTitle = chatItem.querySelector('.chat-item-title')?.textContent.trim() || '';
    const newTitle = await showInputModal('Переименовать чат', 'Новое название:', currentTitle);

    if (!newTitle || newTitle.trim() === currentTitle) return;

    const loader = showLoading('Сохранение...');

    try {
        const response = await authFetch(`${API_BASE}/chats/${chatId}/`, {
            method: 'PATCH',
            body: JSON.stringify({ 
                title: newTitle.trim(),
                name: newTitle.trim(),  // На случай, если API ожидает name
            }),
        });

        if (response.ok) {
            const data = await response.json();
            const updatedTitle = data.title || data.name || newTitle.trim();
            chatItem.querySelector('.chat-item-title').textContent = updatedTitle;
            showNotification('Название чата обновлено', 'success');
        } else {
            const error = await response.json().catch(() => ({}));
            throw new Error(error.error || error.detail || 'Не удалось сохранить название');
        }
    } catch (err) {
        showNotification(err.message || 'Ошибка при переименовании', 'error');
        throw err;
    } finally {
        hideLoading(loader);
    }
}

// ==================== УДАЛЕНИЕ ====================
async function deleteChat(chatId, chatItem) {
    const chatTitle = chatItem.querySelector('.chat-item-title')?.textContent.trim() || 'этот чат';
    const confirmed = await showConfirmModal(
        'Удалить чат?', 
        `Удалить чат «${chatTitle}»? Это действие нельзя отменить.`,
        'Удалить', 
        'Отмена', 
        true
    );

    if (!confirmed) return;

    const loader = showLoading('Удаление чата...');
    chatItem.style.transition = 'all 0.35s ease';
    chatItem.style.opacity = '0';
    chatItem.style.transform = 'translateX(-30px)';

    try {
        const response = await authFetch(`${API_BASE}/chats/${chatId}/`, { 
            method: 'DELETE',
        });

        if (response.ok || response.status === 204) {
            setTimeout(() => {
                chatItem.remove();
                showNotification('Чат удалён', 'success');
                
                // Если удалён текущий чат — редирект на главную
                const urlParams = new URLSearchParams(window.location.search);
                if (urlParams.get('chat') === chatId) {
                    window.location.href = '/';
                }
            }, 300);
        } else {
            const error = await response.json().catch(() => ({}));
            throw new Error(error.error || error.detail || 'Не удалось удалить чат');
        }
    } catch (err) {
        chatItem.style.opacity = '1';
        chatItem.style.transform = '';
        showNotification(err.message || 'Ошибка при удалении', 'error');
        throw err;
    } finally {
        hideLoading(loader);
    }
}

// ==================== ИНИЦИАЛИЗАЦИЯ ====================
export function initChatManagement() {
    // Обработчики для кнопок чатов (делегирование)
    document.addEventListener('click', async (e) => {
        const btn = e.target.closest('.chat-action-btn');
        if (!btn) return;

        const chatItem = btn.closest('.chat-item');
        const chatId = chatItem?.dataset.chatId;
        if (!chatId) return;

        const action = btn.dataset.action;
        
        // Блокируем кнопку на время операции
        btn.disabled = true;
        btn.style.opacity = '0.6';

        try {
            if (action === 'rename') {
                await renameChat(chatId, chatItem);
            } else if (action === 'delete') {
                await deleteChat(chatId, chatItem);
            }
        } catch (error) {
            console.error(`[Chat Management] ${action} error:`, error);
        } finally {
            btn.disabled = false;
            btn.style.opacity = '';
        }
    });

    // Кнопка нового чата
    const newChatBtn = document.getElementById('new-chat-btn');
    const mobileNewChatBtn = document.getElementById('mobile-new-chat');
    
    const handleNewChat = (e) => {
        e.preventDefault();
        createNewChat();
    };
    
    if (newChatBtn) {
        newChatBtn.removeEventListener('click', handleNewChat);
        newChatBtn.addEventListener('click', handleNewChat);
    }
    
    if (mobileNewChatBtn) {
        mobileNewChatBtn.removeEventListener('click', handleNewChat);
        mobileNewChatBtn.addEventListener('click', handleNewChat);
    }
}

// ==================== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ====================
function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function showInputModal(title, label, defaultValue = '') {
    return showModal(
        title, 
        `<p>${label}</p><input type="text" class="modal-input" value="${escapeHtml(defaultValue)}" maxlength="120" autofocus>`
    );
}

function showConfirmModal(title, message, confirmText = 'Да', cancelText = 'Отмена', isDanger = false) {
    return showModal(title, `<p>${message}</p>`, confirmText, cancelText, isDanger);
}

function showModal(title, contentHTML, confirmText = 'Сохранить', cancelText = 'Отмена', isDanger = false) {
    return new Promise((resolve) => {
        // Удаляем предыдущие модалки
        document.querySelectorAll('.confirm-modal').forEach(m => m.remove());

        const modal = document.createElement('div');
        modal.className = 'confirm-modal';
        modal.innerHTML = `
            <div class="confirm-modal-overlay"></div>
            <div class="confirm-modal-content">
                <h3>${escapeHtml(title)}</h3>
                ${contentHTML}
                <div class="confirm-modal-actions">
                    <button class="secondary-btn cancel-btn">${cancelText}</button>
                    <button class="primary-btn ${isDanger ? 'danger-btn' : ''} confirm-btn">${confirmText}</button>
                </div>
            </div>
        `;

        document.body.appendChild(modal);
        document.body.style.overflow = 'hidden';
        requestAnimationFrame(() => modal.classList.add('show'));

        const close = (result) => {
            modal.classList.remove('show');
            document.body.style.overflow = '';
            setTimeout(() => modal.remove(), 300);
            resolve(result);
        };

        modal.querySelector('.cancel-btn').addEventListener('click', () => close(null));
        modal.querySelector('.confirm-btn').addEventListener('click', () => {
            const input = modal.querySelector('input');
            close(input ? input.value.trim() : true);
        });
        modal.querySelector('.confirm-modal-overlay').addEventListener('click', () => close(null));

        // Закрытие по Escape
        const handleEsc = (e) => {
            if (e.key === 'Escape') {
                close(null);
                document.removeEventListener('keydown', handleEsc);
            }
        };
        document.addEventListener('keydown', handleEsc);

        // Автофокус на инпут
        setTimeout(() => {
            const input = modal.querySelector('input');
            if (input) input.focus();
        }, 100);
    });
}

function showNotification(message, type = 'success') {
    // Используем глобальную функцию, если она есть
    if (typeof window.showNotification === 'function') {
        window.showNotification(message, type);
        return;
    }
    
    // Fallback
    const toastContainer = document.getElementById('toast-container') || (() => {
        const c = document.createElement('div');
        c.id = 'toast-container';
        document.body.appendChild(c);
        return c;
    })();

    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.innerHTML = `<span>${escapeHtml(message)}</span><button class="toast-close">✕</button>`;
    toastContainer.appendChild(toast);
    
    toast.querySelector('.toast-close')?.addEventListener('click', () => {
        toast.style.opacity = '0';
        setTimeout(() => toast.remove(), 300);
    });
    
    setTimeout(() => {
        if (toast.parentNode) {
            toast.style.opacity = '0';
            setTimeout(() => toast.remove(), 300);
        }
    }, 4500);
}

function showLoading(message = 'Загрузка...') {
    const loader = document.createElement('div');
    loader.className = 'global-loader';
    loader.innerHTML = `<div class="loader-spinner"></div><span class="loader-text">${message}</span>`;
    document.body.appendChild(loader);
    return loader;
}

function hideLoading(loader) {
    if (loader) {
        loader.style.opacity = '0';
        setTimeout(() => loader.remove(), 300);
    }
}