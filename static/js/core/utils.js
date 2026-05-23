export const debounce = (
    callback,
    delay = 300
) => {
    let timeoutId;

    return (...args) => {
        clearTimeout(timeoutId);

        timeoutId = setTimeout(() => {
            callback(...args);
        }, delay);
    };
};

export const throttle = (
    callback,
    limit = 300
) => {
    let waiting = false;

    return (...args) => {
        if (waiting) {
            return;
        }

        callback(...args);

        waiting = true;

        setTimeout(() => {
            waiting = false;
        }, limit);
    };
};

export const scrollToBottom = (
    element
) => {
    if (!element) {
        return;
    }

    element.scrollTop = element.scrollHeight;
};

export const formatTime = (
    dateString
) => {
    const date = new Date(dateString);

    return date.toLocaleTimeString([], {
        hour: "2-digit",
        minute: "2-digit",
    });
};

export const generateId = () => {
    return Math.random()
        .toString(36)
        .substring(2, 10);
};

export const escapeHtml = (
    unsafe = ""
) => {
    return unsafe
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
};

export const copyToClipboard = async (
    text
) => {
    try {
        await navigator.clipboard.writeText(text);

        return true;
    } catch (error) {
        console.error(
            "Clipboard copy failed:",
            error
        );

        return false;
    }
};