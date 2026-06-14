// js/modules/messages-renderer.js
// =============================================
// Отрисовка сообщений через API v1 (httpOnly куки)
// =============================================

import { authFetch } from './auth.js';

const API_BASE = '/api/v1';

/**
 * Загрузка и отображение сообщений чата.
 * @param {string} chatId - ID чата
 */
export async function loadMessages(chatId) {
    const messagesContainer = document.getElementById('messages');
    if (!messagesContainer) return;

    // Показываем скелетон-загрузку
    messagesContainer.innerHTML = `
        <div class="loading-messages">
            <div class="loading-spinner"></div>
            <span>Загрузка сообщений...</span>
        </div>
    `;

    try {
        const response = await authFetch(`${API_BASE}/chats/${chatId}/messages/`);

        if (!response.ok) {
            if (response.status === 404) {
                messagesContainer.innerHTML = `
                    <div class="empty-state">
                        <h3>Чат не найден</h3>
                        <p>Возможно, он был удалён.</p>
                    </div>
                `;
                return;
            }
            throw new Error(`Ошибка загрузки: ${response.status}`);
        }

        const data = await response.json();

        // API может возвращать { results: [...] } (DRF-пагинация) 
        // или { data: { messages: [...] } } (кастомная обёртка)
        const messages = data.results || data.data?.messages || data.messages || data.data || [];

        if (!messages || messages.length === 0) {
            messagesContainer.innerHTML = `
                <div class="empty-state">
                    <h3>Добро пожаловать в AI Decision Support System</h3>
                    <p>Введите запрос для получения интеллектуальной рекомендации.</p>
                </div>
            `;
            return;
        }

        // Рендерим сообщения
        messagesContainer.innerHTML = messages.map(msg => renderMessage(msg)).join('');

        // Прокрутка вниз
        scrollToBottom();

        // Применяем Markdown к AI-сообщениям
        if (typeof window.renderMarkdown === 'function') {
            window.renderMarkdown();
        }

    } catch (error) {
        console.error('Failed to load messages:', error);
        messagesContainer.innerHTML = `
            <div class="error-messages">
                <p>Ошибка загрузки сообщений</p>
                <button onclick="location.reload()" class="secondary-btn">Повторить</button>
            </div>
        `;
    }
}

/**
 * Рендер одного сообщения.
 * Поддерживает поля: role, content, author, text, created_at.
 */
function renderMessage(message) {
    // Определяем роль сообщения
    const role = message.role || (message.author?.username === 'ai' ? 'assistant' : 'user');
    const content = message.content || message.text || '';
    const messageId = message.id;
    const timestamp = message.created_at 
        ? new Date(message.created_at).toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit' })
        : '';

    if (role === 'user' || role === 'human') {
        return `
            <div class="message user-message" data-message-id="${messageId}">
                <div class="message-header">
                    <span class="message-role">Вы</span>
                    ${timestamp ? `<span class="message-time">${timestamp}</span>` : ''}
                </div>
                <div class="message-content">${escapeHtml(content)}</div>
                <div class="message-actions">
                    <button class="message-action-btn copy-btn" title="Копировать" data-action="copy" data-content="${escapeHtml(content)}">📋</button>
                    <button class="message-action-btn edit-btn" title="Редактировать" data-action="edit" data-message-id="${messageId}">✏️</button>
                </div>
            </div>
        `;
    } else {
        // AI-сообщение
        return `
            <div class="message assistant-message" data-message-id="${messageId}">
                <div class="message-header">
                    <span class="message-role">AI</span>
                    ${timestamp ? `<span class="message-time">${timestamp}</span>` : ''}
                </div>
                <div class="message-content markdown-body" data-raw="${escapeHtml(content)}">${escapeHtml(content)}</div>
                <div class="message-actions">
                    <button class="message-action-btn copy-btn" title="Копировать" data-action="copy" data-content="${escapeHtml(content)}">📋</button>
                    <button class="message-action-btn regenerate-btn" title="Перегенерировать" data-action="regenerate" data-message-id="${messageId}">🔄</button>
                    <button class="message-action-btn like-btn" title="Нравится" data-action="like" data-message-id="${messageId}">👍</button>
                    <button class="message-action-btn dislike-btn" title="Не нравится" data-action="dislike" data-message-id="${messageId}">👎</button>
                </div>
            </div>
        `;
    }
}

/**
 * Отправка нового сообщения.
 * @param {string} chatId - ID чата
 * @param {string} text - Текст сообщения
 * @returns {Promise<Object>} Ответ сервера
 */
export async function sendMessage(chatId, text) {
    const response = await authFetch(`${API_BASE}/chats/${chatId}/messages/`, {
        method: 'POST',
        body: JSON.stringify({ text }),
    });

    if (!response.ok) {
        const error = await response.json().catch(() => ({}));
        throw new Error(error.error || error.detail || 'Не удалось отправить сообщение');
    }

    return await response.json();
}

/**
 * Добавление временного сообщения пользователя (до ответа AI).
 * @param {string} chatId - ID чата
 * @param {string} text - Текст сообщения
 */
export function addUserMessagePlaceholder(chatId, text) {
    const messagesContainer = document.getElementById('messages');
    if (!messagesContainer) return null;

    // Убираем empty-state, если есть
    const emptyState = messagesContainer.querySelector('.empty-state');
    if (emptyState) {
        messagesContainer.innerHTML = '';
    }

    // Создаём временное сообщение
    const tempId = `temp-${Date.now()}`;
    const placeholder = document.createElement('div');
    placeholder.className = 'message user-message sending';
    placeholder.dataset.messageId = tempId;
    placeholder.innerHTML = `
        <div class="message-header">
            <span class="message-role">Вы</span>
        </div>
        <div class="message-content">${escapeHtml(text)}</div>
    `;

    messagesContainer.appendChild(placeholder);
    scrollToBottom();

    return placeholder;
}

/**
 * Добавление ответа AI.
 * @param {Object} message - Объект сообщения от API
 * @param {HTMLElement} userPlaceholder - Временный элемент пользователя
 */
export function addAssistantMessage(message, userPlaceholder = null) {
    const messagesContainer = document.getElementById('messages');
    if (!messagesContainer) return;

    // Заменяем временное сообщение пользователя на настоящее
    if (userPlaceholder) {
        const realUserMessage = {
            id: message.user_message_id || `user-${Date.now()}`,
            role: 'user',
            content: userPlaceholder.querySelector('.message-content')?.textContent || '',
        };
        userPlaceholder.outerHTML = renderMessage(realUserMessage);
    }

    // Добавляем ответ AI
    const assistantHtml = renderMessage(message);
    messagesContainer.insertAdjacentHTML('beforeend', assistantHtml);

    // Прокрутка вниз
    scrollToBottom();

    // Применяем Markdown
    if (typeof window.renderMarkdown === 'function') {
        window.renderMarkdown();
    }
}

/**
 * Добавление стримингового сообщения (печатающийся текст).
 * @param {string} text - Частичный текст
 * @param {string} streamingId - ID элемента стриминга
 */
export function updateStreamingMessage(text, streamingId = 'streaming-message') {
    const messagesContainer = document.getElementById('messages');
    if (!messagesContainer) return;

    let streamingEl = document.getElementById(streamingId);

    if (!streamingEl) {
        // Создаём новый элемент для стриминга
        streamingEl = document.createElement('div');
        streamingEl.id = streamingId;
        streamingEl.className = 'message assistant-message streaming';
        streamingEl.innerHTML = `
            <div class="message-header">
                <span class="message-role">AI</span>
                <span class="streaming-indicator">печатает...</span>
            </div>
            <div class="message-content markdown-body"></div>
        `;
        messagesContainer.appendChild(streamingEl);
    }

    // Обновляем содержимое
    const contentEl = streamingEl.querySelector('.message-content');
    if (contentEl) {
        contentEl.textContent = text;
        // Применяем Markdown
        if (typeof window.renderMarkdown === 'function') {
            window.renderMarkdown();
        }
    }

    scrollToBottom();
}

/**
 * Завершение стриминга — превращаем в обычное сообщение.
 * @param {Object} message - Полный объект сообщения
 * @param {string} streamingId - ID элемента стриминга
 */
export function finalizeStreamingMessage(message, streamingId = 'streaming-message') {
    const streamingEl = document.getElementById(streamingId);
    if (!streamingEl) return;

    // Заменяем стриминговый элемент на обычное сообщение
    streamingEl.outerHTML = renderMessage(message);

    if (typeof window.renderMarkdown === 'function') {
        window.renderMarkdown();
    }
}

/**
 * Обновление существующего сообщения (после редактирования).
 * @param {string} messageId - ID сообщения
 * @param {string} newContent - Новый текст
 */
export function updateMessageContent(messageId, newContent) {
    const messageEl = document.querySelector(`[data-message-id="${messageId}"]`);
    if (!messageEl) return;

    const contentEl = messageEl.querySelector('.message-content');
    if (contentEl) {
        contentEl.textContent = newContent;
        contentEl.dataset.raw = escapeHtml(newContent);
        
        if (typeof window.renderMarkdown === 'function') {
            window.renderMarkdown();
        }
    }
}

/**
 * Удаление сообщения из DOM.
 * @param {string} messageId - ID сообщения
 */
export function removeMessage(messageId) {
    const messageEl = document.querySelector(`[data-message-id="${messageId}"]`);
    if (messageEl) {
        messageEl.style.transition = 'opacity 0.3s, transform 0.3s';
        messageEl.style.opacity = '0';
        messageEl.style.transform = 'scale(0.95)';
        setTimeout(() => messageEl.remove(), 300);
    }
}

/**
 * Прокрутка контейнера сообщений вниз.
 */
function scrollToBottom() {
    const messagesSection = document.getElementById('messages');
    if (messagesSection) {
        requestAnimationFrame(() => {
            messagesSection.scrollTop = messagesSection.scrollHeight;
        });
    }
}

/**
 * Экранирование HTML.
 */
function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// ==================== ОБРАБОТЧИКИ ДЕЙСТВИЙ С СООБЩЕНИЯМИ ====================
// Делегирование кликов по кнопкам действий

document.addEventListener('click', async (e) => {
    const btn = e.target.closest('.message-action-btn');
    if (!btn) return;

    const action = btn.dataset.action;
    const messageId = btn.dataset.messageId;
    const content = btn.dataset.content;

    switch (action) {
        case 'copy':
            await handleCopy(content);
            break;
        case 'edit':
            await handleEdit(messageId);
            break;
        case 'regenerate':
            await handleRegenerate(messageId);
            break;
        case 'like':
            await handleReaction(messageId, 'like');
            break;
        case 'dislike':
            await handleReaction(messageId, 'dislike');
            break;
    }
});

async function handleCopy(text) {
    try {
        await navigator.clipboard.writeText(text);
        showNotification('Скопировано!', 'success');
    } catch {
        // Fallback
        const textarea = document.createElement('textarea');
        textarea.value = text;
        document.body.appendChild(textarea);
        textarea.select();
        document.execCommand('copy');
        document.body.removeChild(textarea);
        showNotification('Скопировано!', 'success');
    }
}

async function handleEdit(messageId) {
    const messageEl = document.querySelector(`[data-message-id="${messageId}"]`);
    if (!messageEl) return;

    const contentEl = messageEl.querySelector('.message-content');
    if (!contentEl) return;

    const currentText = contentEl.textContent;
    
    // Создаём инлайн-редактор
    const textarea = document.createElement('textarea');
    textarea.value = currentText;
    textarea.className = 'message-edit-textarea';
    textarea.style.cssText = 'width: 100%; min-height: 100px; padding: 10px; border: 1px solid #8a2be2; border-radius: 8px; font-family: inherit; font-size: inherit;';
    
    contentEl.replaceWith(textarea);
    textarea.focus();
    
    // Сохранение по Ctrl+Enter
    const saveHandler = async (e) => {
        if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) {
            e.preventDefault();
            const newText = textarea.value.trim();
            if (!newText || newText === currentText) {
                textarea.replaceWith(contentEl);
                return;
            }
            
            try {
                const response = await authFetch(`${API_BASE}/messages/${messageId}/`, {
                    method: 'PATCH',
                    body: JSON.stringify({ text: newText }),
                });
                
                if (response.ok) {
                    updateMessageContent(messageId, newText);
                    showNotification('Сообщение обновлено', 'success');
                } else {
                    throw new Error('Не удалось обновить');
                }
            } catch (err) {
                showNotification('Ошибка при редактировании', 'error');
                textarea.replaceWith(contentEl);
            }
            
            textarea.removeEventListener('keydown', saveHandler);
        }
        
        // Отмена по Escape
        if (e.key === 'Escape') {
            textarea.replaceWith(contentEl);
            textarea.removeEventListener('keydown', saveHandler);
        }
    };
    
    textarea.addEventListener('keydown', saveHandler);
}

async function handleRegenerate(messageId) {
    const messageEl = document.querySelector(`[data-message-id="${messageId}"]`);
    if (!messageEl) return;

    const chatId = new URLSearchParams(window.location.search).get('chat');
    if (!chatId) return;

    try {
        const response = await authFetch(`${API_BASE}/chats/${chatId}/regenerate/`, {
            method: 'POST',
            body: JSON.stringify({ message_id: messageId }),
        });

        if (response.ok) {
            const data = await response.json();
            const newMessage = data.data || data;
            finalizeStreamingMessage(newMessage, `regenerate-${messageId}`);
            showNotification('Ответ перегенерирован', 'success');
        } else {
            throw new Error('Не удалось перегенерировать');
        }
    } catch (err) {
        showNotification('Ошибка при перегенерации', 'error');
    }
}

async function handleReaction(messageId, type) {
    try {
        const response = await authFetch(`${API_BASE}/messages/${messageId}/reaction/`, {
            method: 'POST',
            body: JSON.stringify({ reaction: type }),
        });

        if (response.ok) {
            showNotification(type === 'like' ? '👍 Спасибо за отзыв!' : '👎 Принято', 'success');
        }
    } catch (err) {
        console.error('Reaction error:', err);
    }
}

function showNotification(message, type = 'success') {
    if (typeof window.showNotification === 'function') {
        window.showNotification(message, type);
        return;
    }
    
    const toastContainer = document.getElementById('toast-container') || (() => {
        const c = document.createElement('div');
        c.id = 'toast-container';
        document.body.appendChild(c);
        return c;
    })();

    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.innerHTML = `<span>${message}</span>`;
    toastContainer.appendChild(toast);
    setTimeout(() => {
        toast.style.opacity = '0';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

export { escapeHtml, showNotification, scrollToBottom };