import {
    $$,
    addClass,
    removeClass,
} from "../core/dom.js";

export const initModals = () => {
    const openButtons =
        $$("[data-modal-open]");

    const closeButtons =
        $$("[data-modal-close]");

    if (
        !openButtons.length &&
        !closeButtons.length
    ) {
        return;
    }

    bindOpenButtons(openButtons);
    bindCloseButtons(closeButtons);
    bindOverlayClose();
    bindEscapeClose();
};

const bindOpenButtons = (
    buttons
) => {
    buttons.forEach((button) => {
        button.addEventListener(
            "click",
            () => {
                const modalId =
                    button.dataset
                        .modalOpen;

                const modal =
                    document.getElementById(
                        modalId
                    );

                if (!modal) {
                    return;
                }

                openModal(modal);
            }
        );
    });
};

const bindCloseButtons = (
    buttons
) => {
    buttons.forEach((button) => {
        button.addEventListener(
            "click",
            () => {
                const modal =
                    button.closest(
                        ".modal"
                    );

                if (!modal) {
                    return;
                }

                closeModal(modal);
            }
        );
    });
};

const bindOverlayClose = () => {
    const modals =
        $$(".modal");

    modals.forEach((modal) => {
        modal.addEventListener(
            "click",
            (event) => {
                if (
                    event.target !==
                    modal
                ) {
                    return;
                }

                closeModal(modal);
            }
        );
    });
};

const bindEscapeClose = () => {
    document.addEventListener(
        "keydown",
        (event) => {
            if (
                event.key !== "Escape"
            ) {
                return;
            }

            const activeModal =
                document.querySelector(
                    ".modal.active"
                );

            if (!activeModal) {
                return;
            }

            closeModal(
                activeModal
            );
        }
    );
};

export const openModal = (
    modal
) => {
    addClass(modal, "active");

    document.body.style
        .overflow = "hidden";
};

export const closeModal = (
    modal
) => {
    removeClass(
        modal,
        "active"
    );

    document.body.style
        .overflow = "";
};