// js/modules/message-actions.js
// =============================================
// Управление сообщениями: редактирование, регенерация, реакции
// =============================================

import { authFetch } from './auth.js';
import { updateMessageContent, removeMessage, showNotification } from './messages-renderer.js';

const API_BASE = '/api/v1';

/**
 * Инициализация обработчиков действий с сообщениями.
 * Использует делегирование событий на document.
 */
export function initMessageActions() {
    document.addEventListener('click', async (e) => {
        const btn = e.target.closest('.message-action-btn');
        if (!btn) return;

        const messageEl = btn.closest('.message');
        const messageId = messageEl?.dataset.messageId;
        if (!messageId) return;

        // Определяем действие
        const action = getAction(btn);
        if (!action) return;

        // Блокируем кнопку на время операции
        btn.disabled = true;
        btn.style.opacity = '0.5';

        try {
            switch (action) {
                case 'edit':
                    await handleEdit(messageId, messageEl);
                    break;
                case 'regenerate':
                    await handleRegenerate(messageId, messageEl);
                    break;
                case 'like':
                case 'dislike':
                    await handleReaction(messageId, action);
                    break;
                case 'delete':
                    await handleDelete(messageId, messageEl);
                    break;
            }
        } catch (error) {
            console.error(`[Message Actions] ${action} error:`, error);
            showNotification(error.message || 'Произошла ошибка', 'error');
        } finally {
            btn.disabled = false;
            btn.style.opacity = '';
        }
    });
}

/**
 * Определить действие по классам кнопки.
 */
function getAction(btn) {
    if (btn.classList.contains('edit-btn') || btn.dataset.action === 'edit') return 'edit';
    if (btn.classList.contains('regenerate-btn') || btn.dataset.action === 'regenerate') return 'regenerate';
    if (btn.classList.contains('like-btn') || btn.dataset.action === 'like') return 'like';
    if (btn.classList.contains('dislike-btn') || btn.dataset.action === 'dislike') return 'dislike';
    if (btn.classList.contains('delete-btn') || btn.dataset.action === 'delete') return 'delete';
    if (btn.classList.contains('copy-btn') || btn.dataset.action === 'copy') return 'copy';
    return null;
}

// ==================== РЕДАКТИРОВАНИЕ ====================

async function handleEdit(messageId, messageEl) {
    const contentEl = messageEl.querySelector('.message-content');
    if (!contentEl) return;

    const currentText = contentEl.textContent?.trim() || '';

    // Показываем модалку с текстом
    const newText = await showInputModal(
        'Редактировать сообщение',
        'Введите новый текст:',
        currentText
    );

    if (!newText || newText.trim() === currentText) return;

    // Показываем индикатор сохранения
    const originalHTML = contentEl.innerHTML;
    contentEl.style.opacity = '0.6';
    contentEl.innerHTML = '<em>Сохранение...</em>';

    try {
        const response = await authFetch(`${API_BASE}/messages/${messageId}/`, {
            method: 'PATCH',
            body: JSON.stringify({ text: newText.trim() }),
        });

        if (!response.ok) {
            const error = await response.json().catch(() => ({}));
            throw new Error(error.error || error.detail || 'Не удалось сохранить');
        }

        const data = await response.json();
        const updatedText = data.text || data.content || newText.trim();

        // Обновляем DOM
        updateMessageContent(messageId, updatedText);

        // Если есть соседнее AI-сообщение — обновляем и его
        const nextMessage = messageEl.nextElementSibling;
        if (nextMessage?.classList.contains('assistant-message')) {
            const assistantContent = nextMessage.querySelector('.message-content');
            if (assistantContent && data.assistant_message) {
                const aiText = data.assistant_message.text || data.assistant_message.content || '';
                assistantContent.textContent = aiText;
                assistantContent.dataset.raw = aiText;
                
                if (typeof window.renderMarkdown === 'function') {
                    window.renderMarkdown();
                }
            }
        }

        showNotification('Сообщение обновлено', 'success');

    } catch (err) {
        contentEl.innerHTML = originalHTML;
        throw err;
    } finally {
        contentEl.style.opacity = '';
    }
}

// ==================== ПЕРЕГЕНЕРАЦИЯ ====================

async function handleRegenerate(messageId, messageEl) {
    const contentEl = messageEl.querySelector('.message-content');
    if (!contentEl) return;

    // Находим ID чата из URL или data-атрибута
    const chatId = getCurrentChatId();
    if (!chatId) {
        throw new Error('Не удалось определить чат');
    }

    const originalHTML = contentEl.innerHTML;
    contentEl.style.opacity = '0.6';
    contentEl.innerHTML = '<em>🔄 Перегенерация ответа...</em>';

    try {
        const response = await authFetch(`${API_BASE}/messages/${messageId}/regenerate/`, {
            method: 'POST',
        });

        if (!response.ok) {
            const error = await response.json().catch(() => ({}));
            throw new Error(error.error || error.detail || 'Не удалось перегенерировать');
        }

        const data = await response.json();
        const newContent = data.text || data.content || data.data?.content || '';

        // Обновляем содержимое
        contentEl.textContent = newContent;
        contentEl.dataset.raw = newContent;

        if (typeof window.renderMarkdown === 'function') {
            window.renderMarkdown();
        }

        showNotification('Ответ перегенерирован', 'success');

    } catch (err) {
        contentEl.innerHTML = originalHTML;
        throw err;
    } finally {
        contentEl.style.opacity = '';
    }
}

// ==================== РЕАКЦИИ (ЛАЙК/ДИЗЛАЙК) ====================

async function handleReaction(messageId, type) {
    // Подсвечиваем кнопку
    const btn = document.querySelector(`[data-message-id="${messageId}"].${type}-btn, [data-action="${type}"][data-message-id="${messageId}"]`);
    
    try {
        const response = await authFetch(`${API_BASE}/messages/${messageId}/reaction/`, {
            method: 'POST',
            body: JSON.stringify({ reaction: type }),
        });

        if (response.ok) {
            // Подсвечиваем активную кнопку
            if (btn) btn.classList.add('active');
            
            // Сбрасываем противоположную реакцию
            const oppositeBtn = document.querySelector(
                `[data-message-id="${messageId}"].${type === 'like' ? 'dislike' : 'like'}-btn`
            );
            if (oppositeBtn) oppositeBtn.classList.remove('active');
            
            const message = type === 'like' ? '👍 Спасибо за оценку!' : '👎 Отзыв учтён';
            showNotification(message, 'success');
        } else {
            const error = await response.json().catch(() => ({}));
            throw new Error(error.error || 'Не удалось отправить отзыв');
        }
    } catch (err) {
        showNotification(err.message, 'error');
        throw err;
    }
}

// ==================== УДАЛЕНИЕ ====================

async function handleDelete(messageId, messageEl) {
    const confirmed = await showConfirmModal(
        'Удалить сообщение?',
        'Это действие нельзя отменить.',
        'Удалить',
        'Отмена',
        true
    );

    if (!confirmed) return;

    try {
        const response = await authFetch(`${API_BASE}/messages/${messageId}/`, {
            method: 'DELETE',
        });

        if (response.ok || response.status === 204) {
            removeMessage(messageId);
            showNotification('Сообщение удалено', 'success');
        } else {
            const error = await response.json().catch(() => ({}));
            throw new Error(error.error || error.detail || 'Не удалось удалить');
        }
    } catch (err) {
        showNotification(err.message, 'error');
        throw err;
    }
}

// ==================== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ====================

/**
 * Получить ID текущего чата из URL.
 */
function getCurrentChatId() {
    const params = new URLSearchParams(window.location.search);
    const chatId = params.get('chat');
    if (chatId) return chatId;

    // Попробовать найти в DOM
    const chatInput = document.getElementById('chat-id-input');
    if (chatInput?.value) return chatInput.value;

    return null;
}

/**
 * Модалка с текстовым полем.
 */
function showInputModal(title, label, defaultValue = '') {
    return showModal(
        title,
        `<p>${escapeHtml(label)}</p>
         <textarea class="modal-textarea" rows="4" maxlength="4000" autofocus>${escapeHtml(defaultValue)}</textarea>`
    );
}

/**
 * Модалка подтверждения.
 */
function showConfirmModal(title, message, confirmText = 'Да', cancelText = 'Отмена', isDanger = false) {
    return showModal(title, `<p>${message}</p>`, confirmText, cancelText, isDanger);
}

/**
 * Базовая модалка.
 */
function showModal(title, contentHTML, confirmText = 'Сохранить', cancelText = 'Отмена', isDanger = false) {
    return new Promise((resolve) => {
        // Удаляем предыдущие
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
            const textarea = modal.querySelector('textarea');
            close(textarea ? textarea.value.trim() : true);
        });
        modal.querySelector('.confirm-modal-overlay').addEventListener('click', () => close(null));

        // Escape
        const handleEsc = (e) => {
            if (e.key === 'Escape') {
                close(null);
                document.removeEventListener('keydown', handleEsc);
            }
        };
        document.addEventListener('keydown', handleEsc);

        // Автофокус на поле ввода
        setTimeout(() => {
            const textarea = modal.querySelector('textarea');
            if (textarea) {
                textarea.focus();
                textarea.setSelectionRange(textarea.value.length, textarea.value.length);
            }
        }, 100);
    });
}

function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}