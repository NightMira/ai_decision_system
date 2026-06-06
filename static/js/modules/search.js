// =============================================
// modules/search.js — Поиск + скролл к сообщению
// =============================================

export function initGlobalSearch() {
    const searchBtns = [
        document.getElementById('sidebar-search-global'),
        document.getElementById('bubble-search-global')
    ].filter(btn => btn !== null);
    if (!searchBtns.length) return;

    let modal = null;
    let searchInput = null;

    function createModal() {
        modal = document.createElement('div');
        modal.className = 'search-modal';
        modal.innerHTML = `
            <div class="search-modal-overlay"></div>
            <div class="search-modal-content">
                <div class="search-modal-header">
                    <input type="text" id="modal-search-input" placeholder="Поиск по всем сообщениям..." autocomplete="off">
                    <button class="search-modal-close">✕</button>
                </div>
                <div class="search-modal-results" id="search-results"></div>
            </div>
        `;
        document.body.appendChild(modal);

        modal.querySelector('.search-modal-close').addEventListener('click', closeModal);
        modal.querySelector('.search-modal-overlay').addEventListener('click', closeModal);

        searchInput = modal.querySelector('#modal-search-input');
        searchInput.addEventListener('input', debounce(handleSearch, 280));

        return modal;
    }

    function openModal() {
        if (!modal) modal = createModal();
        modal.style.display = 'flex';
        searchInput.focus();
    }

    function closeModal() {
        if (modal) modal.style.display = 'none';
    }

    function highlightText(text, query) {
        if (!query) return text;
        const regex = new RegExp(`(${query})`, 'gi');
        return text.replace(regex, '<mark class="search-highlight">$1</mark>');
    }

    async function handleSearch(e) {
        const query = e.target.value.trim();
        const container = document.getElementById('search-results');
        if (!container) return;

        if (query.length < 2) {
            container.innerHTML = '<div class="search-hint">Введите минимум 2 символа для поиска</div>';
            return;
        }

        try {
            const res = await fetch(`/search/?q=${encodeURIComponent(query)}`);
            const data = await res.json();

            if (data.results.length === 0) {
                container.innerHTML = `<div class="no-results">Ничего не найдено по запросу «${query}»</div>`;
            } else {
                container.innerHTML = data.results.map(item => `
                    <a href="#" class="search-result-item" 
                       data-chat-id="${item.chat_id}" 
                       data-message-id="${item.message_id}">
                        <div class="search-result-chat">${item.chat_title}</div>
                        <div class="search-result-snippet">${highlightText(item.text, query)}</div>
                    </a>
                `).join('');
            }
        } catch (err) {
            console.error(err);
        }
    }

    // Обработка клика по результату
    document.addEventListener('click', (e) => {
        const resultItem = e.target.closest('.search-result-item');
        if (!resultItem) return;

        const chatId = resultItem.dataset.chatId;
        const messageId = resultItem.dataset.messageId;

        closeModal();

        // Переходим с параметром message_id
        window.location.href = `/?chat=${chatId}&highlight=${messageId}`;
    });

    function scrollToMessage(messageId) {
        const messageEl = document.querySelector(`[data-message-id="${messageId}"]`);
        if (messageEl) {
            messageEl.scrollIntoView({ behavior: "smooth", block: "center" });
            
            // Временная подсветка
            messageEl.classList.add('message-highlight');
            setTimeout(() => {
                messageEl.classList.remove('message-highlight');
            }, 2500);
        }
    }

    function debounce(fn, delay) {
        let timeout;
        return (...args) => {
            clearTimeout(timeout);
            timeout = setTimeout(() => fn(...args), delay);
        };
    }

    searchBtns.forEach(btn => btn.addEventListener('click', openModal));

    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && modal && modal.style.display === 'flex') {
            closeModal();
        }
    });
}