import {
    $$,
    addClass,
    removeClass,
} from "../core/dom.js";

export const initDropdowns = () => {
    const dropdowns =
        $$(".dropdown");

    if (!dropdowns.length) {
        return;
    }

    dropdowns.forEach((dropdown) => {
        const trigger =
            dropdown.querySelector(
                ".dropdown-trigger"
            );

        const menu =
            dropdown.querySelector(
                ".dropdown-menu"
            );

        if (!trigger || !menu) {
            return;
        }

        trigger.addEventListener(
            "click",
            (event) => {
                event.stopPropagation();

                closeAllDropdowns(
                    dropdown
                );

                const isOpen =
                    dropdown.classList.contains(
                        "active"
                    );

                if (isOpen) {
                    removeClass(
                        dropdown,
                        "active"
                    );
                    return;
                }

                addClass(
                    dropdown,
                    "active"
                );
            }
        );
    });

    document.addEventListener(
        "click",
        () => {
            closeAllDropdowns();
        }
    );
};

const closeAllDropdowns = (
    current = null
) => {
    const dropdowns =
        $$(".dropdown");

    dropdowns.forEach((dropdown) => {
        if (dropdown === current) {
            return;
        }

        removeClass(
            dropdown,
            "active"
        );
    });
};