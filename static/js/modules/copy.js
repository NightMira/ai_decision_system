// =============================================
// js/modules/copy.js — Копирование текста + toast уведомления
// =============================================

export function initCopy() {

    // Создаём контейнер для уведомлений (один раз)
    let toastContainer = document.getElementById('toast-container');
    if (!toastContainer) {
        toastContainer = document.createElement('div');
        toastContainer.id = 'toast-container';
        document.body.appendChild(toastContainer);
    }

    /**
     * Показывает toast-уведомление
     */
    function showToast(message, type = 'success') {
        const toast = document.createElement('div');
        toast.className = `toast toast-${type}`;
        toast.innerHTML = `
            <span>${message}</span>
            <button class="toast-close" aria-label="Закрыть">✕</button>
        `;
        toastContainer.appendChild(toast);

        // Клик по кнопке закрытия
        const closeBtn = toast.querySelector('.toast-close');
        closeBtn.addEventListener('click', () => removeToast(toast));

        // Автозакрытие
        const timeout = setTimeout(() => removeToast(toast), 4200);

        // Отменяем автозакрытие при наведении
        toast.addEventListener('mouseenter', () => clearTimeout(timeout));
    }

    function removeToast(toast) {
        toast.style.opacity = '0';
        setTimeout(() => {
            if (toast.parentNode) toast.remove();
        }, 300);
    }

    /**
     * Универсальная функция копирования
     */
    async function copyToClipboard(text, element) {
        try {
            await navigator.clipboard.writeText(text);
            
            // Визуальная обратная связь
            const originalHTML = element.innerHTML;
            element.style.color = '#4ade80';
            element.innerHTML = '✓';
            
            setTimeout(() => {
                element.style.color = '';
                element.innerHTML = originalHTML;
            }, 1600);

        } catch (err) {
            console.error('Clipboard error:', err);
            showToast('Не удалось скопировать текст. Попробуйте выделить вручную.', 'error');
            
            // Fallback для старых браузеров
            try {
                const textarea = document.createElement('textarea');
                textarea.value = text;
                textarea.style.position = 'fixed';
                textarea.style.opacity = '0';
                document.body.appendChild(textarea);
                textarea.select();
                document.execCommand('copy');
                document.body.removeChild(textarea);

                const originalHTML = element.innerHTML;
                element.style.color = '#4ade80';
                element.innerHTML = '✓';
                setTimeout(() => {
                    element.style.color = '';
                    element.innerHTML = originalHTML;
                }, 1600);
            } catch (fallbackErr) {
                console.error('Fallback failed:', fallbackErr);
                showToast('Не удалось скопировать текст', 'error');
            }
        }
    }

    // ==================== Копирование обычных сообщений ====================
    document.addEventListener("click", (e) => {
        const btn = e.target.closest(".copy-btn");
        if (!btn) return;

        const message = btn.closest(".message");
        const content = message?.querySelector(".message-content");
        if (!content) return;

        copyToClipboard(content.innerText.trim(), btn);
    });

    // ==================== Копирование кода ====================
    document.addEventListener("click", (e) => {
        const btn = e.target.closest(".code-copy-btn");
        if (!btn) return;

        const codeBlock = btn.closest('.code-block')?.querySelector('code');
        if (!codeBlock) return;

        copyToClipboard(codeBlock.textContent, btn);
    });
}