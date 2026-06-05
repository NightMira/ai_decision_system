// =============================================
// modules/ui.js — UI утилиты и взаимодействия
// =============================================

export function initUI() {
    const textarea = document.getElementById("prompt-input");
    const sendButton = document.getElementById("send-button");
    const inputContainer = document.querySelector(".input-container");
    const messagesContainer = document.getElementById("messages");

    let scrollBtn = null;
    let ticking = false;

    // ==================== Авторесайз textarea ====================
    function autoResize() {
        if (!textarea) return;
        textarea.style.height = "auto";
        textarea.style.height = Math.min(textarea.scrollHeight, 220) + "px";
    }

    function updateButtonState() {
        if (!sendButton || !textarea) return;
        sendButton.disabled = textarea.value.trim().length === 0;
    }

    // ==================== Кнопка "Вниз" ====================
    function createScrollButton() {
        if (scrollBtn) return scrollBtn;

        scrollBtn = document.createElement("button");
        scrollBtn.id = "scroll-to-bottom";
        scrollBtn.innerHTML = `
            <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3">
                <path d="M12 5v14M5 12l7 7 7-7"/>
            </svg>
        `;
        document.body.appendChild(scrollBtn);
        return scrollBtn;
    }

    function updateScrollButton() {
        if (!messagesContainer || !scrollBtn) return;

        const isNearBottom = messagesContainer.scrollHeight - messagesContainer.scrollTop <= 
                           messagesContainer.clientHeight + 180;

        scrollBtn.style.display = isNearBottom ? "none" : "flex";
        ticking = false;
    }

    // Оптимизированный обработчик скролла
    function onScroll() {
        if (!ticking) {
            requestAnimationFrame(updateScrollButton);
            ticking = true;
        }
    }

    function scrollToBottom(smooth = true) {
        if (!messagesContainer) return;
        messagesContainer.scrollTo({
            top: messagesContainer.scrollHeight,
            behavior: smooth ? "smooth" : "auto"
        });
    }

    function toggleScrollButton() {
        if (!messagesContainer || !scrollBtn) return;
        const isNearBottom = messagesContainer.scrollHeight - messagesContainer.scrollTop <= 
                           messagesContainer.clientHeight + 150;
        scrollBtn.style.display = isNearBottom ? "none" : "flex";
    }

    // ==================== Фокус по клику на контейнер ====================
    function initInputFocus() {
        if (!inputContainer || !textarea) return;

        inputContainer.addEventListener('click', (e) => {
            if (!e.target.closest('button')) {
                textarea.focus();
            }
        });

        // Автофокус при загрузке
        setTimeout(() => {
            if (textarea) textarea.focus();
        }, 600);
    }

    // ==================== Инициализация модуля ====================
    function init() {
        createScrollButton();

        if (messagesContainer) {
            // Passive: true — важная оптимизация!
            messagesContainer.addEventListener("scroll", onScroll, { passive: true });

            // Первоначальное обновление
            setTimeout(updateScrollButton, 100);
        }

        if (messagesContainer) {
            messagesContainer.addEventListener("scroll", toggleScrollButton);
        }

        if (textarea) {
            textarea.addEventListener("input", () => {
                autoResize();
                updateButtonState();
            });
        }

        initInputFocus();
        autoResize();
        updateButtonState();
    }

    init();

    // Возвращаем публичные методы
    return {
        scrollToBottom,
        autoResize,
        updateButtonState
    };
}