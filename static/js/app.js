document.addEventListener("DOMContentLoaded", () => {
    const textarea = document.getElementById("prompt-input");
    const sendButton = document.getElementById("send-button");
    const form = document.querySelector(".chat-form");
    const messages = document.querySelector(".messages");

    function scrollToBottom() {
        if (!messages) return;

        requestAnimationFrame(() => {
            messages.scrollTop = messages.scrollHeight;
        });

        setTimeout(() => {
            messages.scrollTop = messages.scrollHeight;
        }, 50);
    }

    scrollToBottom();

    if (!textarea || !sendButton || !form) {
        return;
    }

    function updateButtonState() {
        sendButton.disabled = textarea.value.trim().length === 0;
    }

    function autoResize() {
        textarea.style.height = "auto";
        textarea.style.height =
            Math.min(textarea.scrollHeight, 220) + "px";
    }

    textarea.addEventListener("input", () => {
        autoResize();
        updateButtonState();
    });

    textarea.addEventListener("keydown", (event) => {
        if (
            event.key === "Enter" &&
            !event.shiftKey &&
            !event.isComposing
        ) {
            event.preventDefault();

            if (!sendButton.disabled) {
                form.requestSubmit();
            }
        }
    });

    form.addEventListener("submit", () => {
        sendButton.disabled = true;
        sendButton.textContent = "Генерация...";
    });

    autoResize();
    updateButtonState();
    scrollToBottom();
});