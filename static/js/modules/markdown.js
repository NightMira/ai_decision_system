// =============================================
// js/modules/markdown.js — Markdown rendering
// =============================================

export function initMarkdown() {
    // ==================== Markdown Rendering ====================
    function renderMarkdown() {
        document.querySelectorAll('.message-content.markdown-body').forEach(el => {
            let rawMarkdown = el.getAttribute('data-raw') || el.textContent.trim();
            if (!rawMarkdown) return;

            // Исправляем распространённые ошибки модели
            rawMarkdown = rawMarkdown
                .replace(/\[\s*(.+?)\s*\]/g, '$$$1$$')           // [formula] → $$formula$$
                .replace(/\\\(/g, '$').replace(/\\\)/g, '$');    // \( \) → $

            let html = marked.parse(rawMarkdown, {
                breaks: true,
                gfm: true,
                headerIds: false,
                mangle: false
            });

            html = DOMPurify.sanitize(html , {
                ALLOWED_TAGS: ['p','br','h1','h2','h3','h4','h5','h6','ul','ol','li',
                            'strong','em','code','pre','blockquote','table','thead',
                            'tbody','tr','th','td','a','img'],
                ALLOWED_ATTR: ['href', 'src', 'alt', 'class'],
                FORBID_TAGS: ['script', 'style', 'iframe', 'object', 'embed'],
                FORBID_ATTR: ['onerror', 'onload', 'onclick', 'onmouseover'],
                ADD_ATTR: ['target'] // для ссылок
            });
            el.innerHTML = html;

            // Улучшение блоков кода
            enhanceCodeBlocks(el);

            // Подсветка кода Highlight.js
            el.querySelectorAll('pre code').forEach(block => {
                hljs.highlightElement(block);
            });

            // Математика KaTeX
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

            // Создаём обёртку
            const wrapper = document.createElement('div');
            wrapper.className = 'code-block';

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

            pre.parentNode.insertBefore(wrapper, pre);
            wrapper.appendChild(header);
            wrapper.appendChild(pre);

            // Копирование кода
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

    // Запуск рендеринга
    function init() {
        renderMarkdown();
    }

    init();

    // Публичный API
    return {
        renderMarkdown
    };
}