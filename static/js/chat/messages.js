import { $$, addClass, removeClass } from "../core/dom.js";

export const initMessageInteractions = () => {
    const messages = $$(".message");

    if (!messages.length) {
        return;
    }

    messages.forEach((message) => {
        initHighlight(message);
        initCopy(message);
    });
};

const initHighlight = (
    message
) => {
    message.addEventListener(
        "click",
        () => {
            addClass(
                message,
                "highlight-message"
            );

            setTimeout(() => {
                removeClass(
                    message,
                    "highlight-message"
                );
            }, 3500);
        }
    );
};

const initCopy = (
    message
) => {
    const content =
        message.querySelector(
            ".message-content"
        );

    if (!content) {
        return;
    }

    message.addEventListener(
        "dblclick",
        async () => {
            try {
                await navigator.clipboard.writeText(
                    content.innerText
                );

                showCopiedState(message);
            } catch (error) {
                console.error(
                    "Copy failed:",
                    error
                );
            }
        }
    );
};

const showCopiedState = (
    message
) => {
    const oldOutline =
        message.style.outline;

    message.style.outline =
        "1px solid rgba(138,43,226,0.7)";

    setTimeout(() => {
        message.style.outline =
            oldOutline;
    }, 1200);
};