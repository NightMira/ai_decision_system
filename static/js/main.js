// =============================================
// main.js — Главный файл приложения
// =============================================

import { initUI } from './modules/ui.js';
import { initMarkdown } from './modules/markdown.js';
import { initSidebar } from './modules/sidebar.js';
import { initTheme } from './modules/theme.js';
import { initCopy } from './modules/copy.js';
import { initGlobalSearch } from './modules/search.js';

document.addEventListener("DOMContentLoaded", () => {
    console.log("%c🚀 MirGame AI DSS initialized", "color: #8a2be2; font-weight: bold;");

    initTheme();
    initSidebar();
    initUI();
    initMarkdown();
    initCopy();
    initGlobalSearch();
});