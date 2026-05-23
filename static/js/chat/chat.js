import { $, on } from "../core/dom.js";
import { scrollToBottom } from "../core/utils.js";
import { api } from "../core/api.js";

export const initChat = () => {
    const form = $(".chat-form");
    const textarea = $(".chat-form textarea");
    const messagesContainer = $(".messages");
    const sendButton = $("#send-button");

    if (
        !form ||
        !textarea ||
        !messagesContainer
    ) {
        return;
    }

    scrollToBottom(messagesContainer);

    on(form, "submit", async (event) => {
        event.preventDefault();

        const message = textarea.value.trim();

        if (!message) {
            return;
        }

        const url =
            form.dataset.chatUrl;

        const csrfToken =
            document.querySelector(
                "[name=csrfmiddlewaretoken]"
            )?.value;

        toggleLoading(true);

        appendMessage({
            role: "user",
            content: message,
        });

        textarea.value = "";
        textarea.style.height = "auto";

        try {
            const response =
                await api.post(url, {
                    message,
                }, {
                    headers: {
                        "X-CSRFToken":
                            csrfToken,
                    },
                });

            appendMessage({
                role: "assistant",
                content:
                    response.message ||
                    "Нет ответа.",
            });

        } catch (error) {
            console.error(error);

            appendError(
                "Ошибка при отправке сообщения."
            );
        } finally {
            toggleLoading(false);
        }
    });

    const appendMessage = ({
        role,
        content,
    }) => {
        const messageElement =
            document.createElement("div");

        messageElement.className =
            `message ${role}-message`;

        messageElement.innerHTML = `
            <div class="message-role">
                ${role === "user"
                    ? "Вы"
                    : "Ассистент"}
            </div>

            <div class="message-content">
                ${content}
            </div>
        `;

        messagesContainer.appendChild(
            messageElement
        );

        scrollToBottom(messagesContainer);
    };

    const appendError = (
        text
    ) => {
        const errorElement =
            document.createElement("div");

        errorElement.className =
            "message error-message";

        errorElement.innerHTML = `
            <div class="message-role">
                Ошибка
            </div>

            <div class="message-content">
                ${text}
            </div>
        `;

        messagesContainer.appendChild(
            errorElement
        );

        scrollToBottom(messagesContainer);
    };

    const toggleLoading = (
        isLoading
    ) => {
        sendButton.disabled =
            isLoading;

        sendButton.textContent =
            isLoading
                ? "Отправка..."
                : "Отправить";
    };
};