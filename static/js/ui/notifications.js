import {
    $,
    addClass,
    removeClass,
} from "../core/dom.js";

let notificationTimeout;

export const initNotifications = () => {
    const notification = $(
        ".notification"
    );

    if (!notification) {
        return;
    }

    showNotification(notification);
};

export const createNotification = (
    message,
    type = "info"
) => {
    removeExistingNotification();

    const notification =
        document.createElement("div");

    notification.className =
        `notification notification-${type}`;

    notification.innerHTML = `
        <div class="notification-content">
            ${message}
        </div>

        <button
            class="notification-close"
            type="button"
            aria-label="Закрыть"
        >
            ×
        </button>
    `;

    document.body.appendChild(
        notification
    );

    bindCloseButton(notification);

    requestAnimationFrame(() => {
        addClass(
            notification,
            "active"
        );
    });

    autoHide(notification);
};

const showNotification = (
    notification
) => {
    addClass(
        notification,
        "active"
    );

    bindCloseButton(notification);

    autoHide(notification);
};

const bindCloseButton = (
    notification
) => {
    const closeButton =
        notification.querySelector(
            ".notification-close"
        );

    if (!closeButton) {
        return;
    }

    closeButton.addEventListener(
        "click",
        () => {
            hideNotification(
                notification
            );
        }
    );
};

const autoHide = (
    notification
) => {
    clearTimeout(
        notificationTimeout
    );

    notificationTimeout =
        setTimeout(() => {
            hideNotification(
                notification
            );
        }, 4000);
};

const hideNotification = (
    notification
) => {
    removeClass(
        notification,
        "active"
    );

    setTimeout(() => {
        notification.remove();
    }, 250);
};

const removeExistingNotification =
    () => {
        const existing =
            $(
                ".notification"
            );

        if (!existing) {
            return;
        }

        existing.remove();
    };