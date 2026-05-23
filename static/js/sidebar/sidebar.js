import {
    $,
    addClass,
    removeClass,
} from "../core/dom.js";

const STORAGE_KEY =
    "sidebar-collapsed";

export const initSidebar = () => {
    const layout = $(".layout");

    const toggleButton = $(
        ".sidebar-toggle-btn"
    );

    if (
        !layout ||
        !toggleButton
    ) {
        return;
    }

    restoreSidebarState(layout);

    toggleButton.addEventListener(
        "click",
        () => {
            const collapsed =
                layout.classList.contains(
                    "sidebar-collapsed"
                );

            if (collapsed) {
                expandSidebar(layout);
            } else {
                collapseSidebar(layout);
            }
        }
    );
};

const collapseSidebar = (
    layout
) => {
    addClass(
        layout,
        "sidebar-collapsed"
    );

    localStorage.setItem(
        STORAGE_KEY,
        "true"
    );
};

const expandSidebar = (
    layout
) => {
    removeClass(
        layout,
        "sidebar-collapsed"
    );

    localStorage.setItem(
        STORAGE_KEY,
        "false"
    );
};

const restoreSidebarState = (
    layout
) => {
    const saved =
        localStorage.getItem(
            STORAGE_KEY
        );

    if (saved === "true") {
        addClass(
            layout,
            "sidebar-collapsed"
        );
    }
};