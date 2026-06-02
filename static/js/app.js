// =============================================
// app.js — Главный JavaScript файл чата
// =============================================

document.addEventListener("DOMContentLoaded", () => {

    // ==================== Основные элементы ====================
    const textarea = document.getElementById("prompt-input");
    const sendButton = document.getElementById("send-button");
    const form = document.querySelector(".chat-form");
    const messagesContainer = document.getElementById("messages");
    const layout = document.querySelector(".layout");
    const chatMain = document.querySelector(".chat-main");

    // ==================== Markdown + Highlight + KaTeX ====================
    function renderMarkdown() {
        document.querySelectorAll('.message-content.markdown-body').forEach(el => {
            let rawMarkdown = el.getAttribute('data-raw') || el.textContent.trim();
            if (!rawMarkdown) return;

            // Исправляем формулы
            rawMarkdown = rawMarkdown
                .replace(/\[\s*(.+?)\s*\]/g, '$$$1$$')
                .replace(/\\\(/g, '$').replace(/\\\)/g, '$');

            let html = marked.parse(rawMarkdown, {
                breaks: true,
                gfm: true,
                headerIds: false,
                mangle: false
            });

            html = DOMPurify.sanitize(html);
            el.innerHTML = html;

            enhanceCodeBlocks(el);

            // Подсветка кода
            el.querySelectorAll('pre code').forEach(block => {
                hljs.highlightElement(block);
            });

            // KaTeX
            renderMathInElement(el, {
                delimiters: [
                    {left: "$$", right: "$$", display: true},
                    {left: "$", right: "$", display: false},
                    {left: "\\(", right: "\\)", display: false}
                ],
                throwOnError: false
            });
        });
    }

    function enhanceCodeBlocks(container) {
        container.querySelectorAll('pre code').forEach((codeBlock) => {
            const pre = codeBlock.parentElement;
            let lang = 'TEXT';
            const match = codeBlock.className.match(/language-(\w+)/);
            if (match) lang = match[1].toUpperCase();

            const codeBlockWrapper = document.createElement('div');
            codeBlockWrapper.className = 'code-block';

            const header = document.createElement('div');
            header.className = 'code-header';
            header.innerHTML = `
                <span class="code-language">${lang}</span>
                <button class="code-copy-btn icon-link" title="Копировать код">
                    <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                        <rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect>
                        <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path>
                    </svg>
                </button>
            `;

            pre.parentNode.insertBefore(codeBlockWrapper, pre);
            codeBlockWrapper.appendChild(header);
            codeBlockWrapper.appendChild(pre);

            // Копирование
            const copyBtn = header.querySelector('.code-copy-btn');
            copyBtn.addEventListener('click', () => {
                const text = codeBlock.textContent;
                navigator.clipboard.writeText(text).then(() => {
                    const original = copyBtn.innerHTML;
                    copyBtn.style.color = '#4ade80';
                    copyBtn.innerHTML = '✓';
                    setTimeout(() => {
                        copyBtn.style.color = '';
                        copyBtn.innerHTML = original;
                    }, 1600);
                });
            });
        });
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

	// ==================== Фокус на поле ввода ====================
	function initInputFocus() {
		const inputContainer = document.querySelector('.input-container');
		const textarea = document.getElementById("prompt-input");

		if (!inputContainer || !textarea) return;

		// Клик по контейнеру → фокус на textarea
		inputContainer.addEventListener('click', (e) => {
			// Не фокусируем, если кликнули по кнопкам
			if (!e.target.closest('button')) {
				textarea.focus();
			}
		});

		// Автофокус при загрузке страницы
		setTimeout(() => {
			textarea.focus();
		}, 600);
	}

    // ==================== Автоскролл и кнопка "Вниз" ====================
	let scrollBtn = null;

	function createScrollButton() {
		if (scrollBtn) return scrollBtn;

		scrollBtn = document.createElement("button");
		scrollBtn.id = "scroll-to-bottom";
		scrollBtn.innerHTML = '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"> <path d="M12 5v14M5 12l7 7 7-7"/> </svg>';
		scrollBtn.addEventListener("click", () => scrollToBottom());
		document.body.appendChild(scrollBtn);
		return scrollBtn;
	}

	function scrollToBottom(smooth = true) {
		if (!messagesContainer) return;

		const behavior = smooth ? "smooth" : "auto";
		messagesContainer.scrollTo({
			top: messagesContainer.scrollHeight,
			behavior: behavior
		});
	}

	function toggleScrollButton() {
		if (!messagesContainer || !scrollBtn) return;
		
		const isNearBottom = messagesContainer.scrollHeight - messagesContainer.scrollTop <=
		   messagesContainer.clientHeight + 150;
		
		scrollBtn.style.display = isNearBottom ? "none" : "flex";
	}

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

	// ==================== Sidebar (Desktop + Mobile) ====================
	function initSidebar() {
		const layout = document.querySelector(".layout");
		const sidebar = document.getElementById("sidebar");
		const toggleBtn = document.getElementById("sidebar-toggle");     // кнопка внутри sidebar
		const expandBtn = document.getElementById("expand-sidebar");     // кнопка в bubble

		if (!layout || !sidebar) return;

		function isMobile() {
			return window.innerWidth <= 768;
		}

		function openSidebar() {
			if(isMobile()) {
				layout.classList.add("sidebar-open");
			} else {
				layout.classList.remove("sidebar-collapsed");
			}
		}

		function closeSidebar() {
			if(isMobile()) {
				layout.classList.remove("sidebar-open");
			} else {
				layout.classList.add("sidebar-collapsed");
			}
		}

		if(toggleBtn) {
			toggleBtn.addEventListener("click", closeSidebar)
		}
		
		if(expandBtn) {
			expandBtn.addEventListener("click", openSidebar)
		}

		// if (toggleBtn) toggleBtn.title = collapsed ? "Развернуть меню" : "Скрыть меню";
		// if (expandBtn) expandBtn.title = collapsed ? "Развернуть меню" : "Скрыть меню";

		// ==================== MOBILE (Full screen) ====================
		let startX = 0;

		// Swipe gestures
		document.addEventListener("touchstart", (e) => {
			startX = e.changedTouches[0].screenX;
		}, { passive: true });

		document.addEventListener("touchend", (e) => {
			const endX = e.changedTouches[0].screenX;
			const diff = startX - endX;

			if (diff > 80 && layout.classList.contains("sidebar-open")) {
				closeSidebar();                    // swipe left → close
			} else if (diff < -100 && !layout.classList.contains("sidebar-open")) {
				openSidebar();                     // swipe right → open
			}
		}, { passive: true });
	}

    // ==================== Копирование сообщений ====================
    function initCopyButtons() {
        document.addEventListener("click", (e) => {
            const copyBtn = e.target.closest(".copy-btn");
            if (!copyBtn) return;

            const message = copyBtn.closest(".message");
            const contentEl = message?.querySelector(".message-content");
            if (!contentEl) return;

            navigator.clipboard.writeText(contentEl.innerText.trim()).then(() => {
                const original = copyBtn.innerHTML;
                copyBtn.style.color = "#4ade80";
                setTimeout(() => {
                    copyBtn.style.color = "";
                    copyBtn.innerHTML = original;
                }, 1600);
            });
        });
    }

    // ==================== Инициализация ====================
    function init() {
        createScrollButton();

		// Скролл
        if (messagesContainer) {
            messagesContainer.addEventListener("scroll", toggleScrollButton);

            setTimeout(() => {
                scrollToBottom(false);
                toggleScrollButton();
                renderMarkdown();
                updateChatBackground();
            }, 120);
        }

        initFormHandlers();
        initSidebar();
        initCopyButtons();
		initInputFocus();
        autoResize();
        updateButtonState();
    }

    init();
});