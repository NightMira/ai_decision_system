import {
    $,
    $$,
    addClass,
    removeClass,
} from "../core/dom.js";

export const initSearch = () => {
    initChatSearch();
    initMessageSearch();
};

const initChatSearch = () => {
    const input = $("#chat-search");
    const chatItems =
        $$(".chat-item");
    const emptyState = $(
        ".no-chat-results"
    );

    if (!input || !chatItems.length) {
        return;
    }

    input.addEventListener(
        "input",
        () => {
            const query =
                input.value
                    .trim()
                    .toLowerCase();

            let visibleCount = 0;

            chatItems.forEach(
                (item) => {
                    const text =
                        item.innerText.toLowerCase();

                    const isVisible =
                        text.includes(query);

                    item.style.display =
                        isVisible
                            ? ""
                            : "none";

                    if (isVisible) {
                        visibleCount += 1;
                    }
                }
            );

            if (!emptyState) {
                return;
            }

            if (
                visibleCount === 0
            ) {
                removeClass(
                    emptyState,
                    "hidden"
                );
            } else {
                addClass(
                    emptyState,
                    "hidden"
                );
            }
        }
    );
};

const initMessageSearch = () => {
    const input = $(
        "#message-search"
    );

    const results = $(
        "#message-search-results"
    );

    const messages =
        $$(".message");

    if (
        !input ||
        !results ||
        !messages.length
    ) {
        return;
    }

    input.addEventListener(
        "input",
        () => {
            const query =
                input.value
                    .trim()
                    .toLowerCase();

            if (!query) {
                results.innerHTML = "";
                removeClass(
                    results,
                    "active"
                );
                return;
            }

            const matches =
                messages.filter(
                    (message) => {
                        return message.innerText
                            .toLowerCase()
                            .includes(query);
                    }
                );

            renderResults(
                matches,
                query,
                results
            );
        }
    );
};

const renderResults = (
    matches,
    query,
    container
) => {
    if (!matches.length) {
        container.innerHTML = `
            <div class="search-empty">
                Ничего не найдено
            </div>
        `;

        addClass(
            container,
            "active"
        );

        return;
    }

    container.innerHTML =
        matches
            .slice(0, 10)
            .map((message, index) => {
                const content =
                    message.querySelector(
                        ".message-content"
                    )?.innerText || "";

                const snippet =
                    createSnippet(
                        content,
                        query
                    );

                return `
                    <button
                        class="search-result-item"
                        data-message-index="${index}"
                    >
                        <div class="search-result-title">
                            Совпадение
                        </div>

                        <div class="search-result-snippet">
                            ${snippet}
                        </div>
                    </button>
                `;
            })
            .join("");

    addClass(
        container,
        "active"
    );

    bindResultClicks(
        matches,
        container
    );
};

const bindResultClicks = (
    matches,
    container
) => {
    const items =
        container.querySelectorAll(
            ".search-result-item"
        );

    items.forEach((item) => {
        item.addEventListener(
            "click",
            () => {
                const index =
                    Number(
                        item.dataset
                            .messageIndex
                    );

                const target =
                    matches[index];

                if (!target) {
                    return;
                }

                target.scrollIntoView({
                    behavior: "smooth",
                    block: "center",
                });

                addClass(
                    target,
                    "highlight-message"
                );

                setTimeout(() => {
                    removeClass(
                        target,
                        "highlight-message"
                    );
                }, 3500);
            }
        );
    });
};

const createSnippet = (
    text,
    query
) => {
    const lower =
        text.toLowerCase();

    const index =
        lower.indexOf(query);

    if (index === -1) {
        return text.slice(0, 120);
    }

    const start =
        Math.max(index - 40, 0);

    const end =
        Math.min(
            index + 80,
            text.length
        );

    return `...${text.slice(
        start,
        end
    )}...`;
};