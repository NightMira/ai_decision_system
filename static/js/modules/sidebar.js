// =============================================
// js/modules/sidebar.js — Управление боковой панелью
// =============================================

export function initSidebar() {
    const layout = document.querySelector(".layout");
    const sidebar = document.getElementById("sidebar");
    const toggleBtn = document.getElementById("sidebar-toggle");
    const expandBtn = document.getElementById("expand-sidebar");

    if (!layout || !sidebar) return;

    const STORAGE_KEY = "sidebarCollapsed";

    // ==================== DESKTOP LOGIC ====================
    if (window.innerWidth > 768) {
        const isCollapsed = localStorage.getItem(STORAGE_KEY) === "true";
        if (isCollapsed) {
            layout.classList.add("sidebar-collapsed");
        }

        function toggleSidebar() {
            layout.classList.toggle("sidebar-collapsed");
            const collapsed = layout.classList.contains("sidebar-collapsed");
            
            localStorage.setItem(STORAGE_KEY, collapsed);

            const title = collapsed ? "Развернуть меню" : "Скрыть меню";
            if (toggleBtn) toggleBtn.title = title;
            if (expandBtn) expandBtn.title = title;
        }

        if (toggleBtn) toggleBtn.addEventListener("click", toggleSidebar);
        if (expandBtn) expandBtn.addEventListener("click", toggleSidebar);

        return;
    }

    // ==================== MOBILE LOGIC (Full screen) ====================
    function openSidebar() {
        layout.classList.add("sidebar-open");
    }

    function closeSidebar() {
        layout.classList.remove("sidebar-open");
    }

    // Клик по кнопке в bubble
    if (expandBtn) {
        expandBtn.addEventListener("click", (e) => {
            e.stopPropagation();
            openSidebar();
        });
    }

    // Закрытие по клику вне sidebar
    layout.addEventListener("click", (e) => {
        if (layout.classList.contains("sidebar-open") && 
            !sidebar.contains(e.target)) {
            closeSidebar();
        }
    });

    // Закрытие по Escape
    document.addEventListener("keydown", (e) => {
        if (e.key === "Escape" && layout.classList.contains("sidebar-open")) {
            closeSidebar();
        }
    });

    // Swipe gestures
    let startX = 0;

    document.addEventListener("touchstart", (e) => {
        startX = e.changedTouches[0].screenX;
    }, { passive: true });

    document.addEventListener("touchend", (e) => {
        const endX = e.changedTouches[0].screenX;
        const diff = startX - endX;

        if (diff > 80 && layout.classList.contains("sidebar-open")) {
            closeSidebar();           // swipe left → close
        } else if (diff < -100 && !layout.classList.contains("sidebar-open")) {
            openSidebar();            // swipe right → open
        }
    }, { passive: true });
}