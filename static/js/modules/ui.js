// =============================================
// modules/ui.js — UI утилиты и взаимодействия
// =============================================

export function initUI() {
    const textarea = document.getElementById("prompt-input");
    const sendButton = document.getElementById("send-button");
    const form = document.querySelector(".chat-form");
    const inputContainer = document.querySelector(".input-container");
    const messagesContainer = document.getElementById("messages");
    const chatMain = document.querySelector(".chat-main");
    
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
        scrollBtn = document.createElement("button");
        scrollBtn.id = "scroll-to-bottom";
        scrollBtn.innerHTML = `
            <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3">
                <path d="M12 5v14M5 12l7 7 7-7"/>
            </svg>
        `;
        scrollBtn.addEventListener("click", () => scrollToBottom());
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

    // ==================== Обработчики формы ====================
	function initFormHandlers() {
		if (!textarea || !sendButton || !form) return;

		textarea.addEventListener("input", () => {
			autoResize();
			updateButtonState();
		});

		textarea.addEventListener("keydown", (event) => {
			if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
				event.preventDefault();
				if (!sendButton.disabled) {
					form.requestSubmit();
				}
			}
		});

		form.addEventListener("submit", () => {
			sendButton.disabled = true;
			// Можно добавить индикатор генерации здесь
		});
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

    // ==================== Фон чата ====================
	function updateChatBackground() {
		if (!chatMain) return;

		const hasMessages = document.querySelectorAll('.message').length > 1; // Учитываем, что может быть 1 системное сообщение при пустом чате
		
		if (hasMessages) {
			chatMain.classList.remove('empty-chat');
		} else {
			chatMain.classList.add('empty-chat');
		}
	}

    function handleMessageHighlight() {
        const urlParams = new URLSearchParams(window.location.search);
        const messageId = urlParams.get('highlight');

        if (!messageId) return;

        // Даём странице время на рендер сообщений
        setTimeout(() => {
            const messageEl = document.querySelector(`[data-message-id="${messageId}"]`);
            
            if (messageEl) {
                // Отключаем автоскролл вниз на время
                const messagesContainer = document.getElementById('messages');
                if (messagesContainer) {
                    messagesContainer.style.scrollBehavior = 'smooth';
                }

                messageEl.scrollIntoView({
                    behavior: "smooth",
                    block: "center"
                });

                // Подсветка
                messageEl.classList.add('message-highlight');
                
                setTimeout(() => {
                    messageEl.classList.remove('message-highlight');
                }, 3000);
            }
        }, 1200); // Увеличил задержку, чтобы сообщения точно загрузились
    }

    // ==================== Инициализация модуля ====================
    function init() {
        const scrollBtn = createScrollButton();

        updateChatBackground();

        if (messagesContainer) {
            // Passive: true — важная оптимизация!
            messagesContainer.addEventListener("scroll", onScroll, { passive: true });

            // Первоначальное обновление
            setTimeout(() => {
                updateScrollButton();
                scrollToBottom(false);
                handleMessageHighlight();
            }, 100);
        }

        // if (messagesContainer) {
        //     messagesContainer.addEventListener("scroll", toggleScrollButton);
        // }

        initFormHandlers();
        initInputFocus();
        // autoResize();
        // updateButtonState();
    }

    init();

    // Возвращаем публичные методы
    return {
        scrollToBottom,
        autoResize,
        updateButtonState
    };
}