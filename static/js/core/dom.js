export const $ = (selector, scope = document) => {
    return scope.querySelector(selector);
};

export const $$ = (selector, scope = document) => {
    return [...scope.querySelectorAll(selector)];
};

export const on = (
    element,
    event,
    handler,
    options = {}
) => {
    if (!element) {
        return;
    }

    element.addEventListener(
        event,
        handler,
        options
    );
};

export const createElement = (
    tag,
    className = "",
    content = ""
) => {
    const element = document.createElement(tag);

    if (className) {
        element.className = className;
    }

    if (content) {
        element.innerHTML = content;
    }

    return element;
};

export const toggleClass = (
    element,
    className
) => {
    if (!element) {
        return;
    }

    element.classList.toggle(className);
};

export const addClass = (
    element,
    className
) => {
    if (!element) {
        return;
    }

    element.classList.add(className);
};

export const removeClass = (
    element,
    className
) => {
    if (!element) {
        return;
    }

    element.classList.remove(className);
};