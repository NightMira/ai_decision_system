export const initTextareaAutosize = (
    textareaSelector = "textarea"
) => {
    const textarea = document.querySelector(
        textareaSelector
    );

    if (!textarea) {
        return;
    }

    const resize = () => {
        textarea.style.height = "auto";

        textarea.style.height =
            `${textarea.scrollHeight}px`;
    };

    textarea.addEventListener(
        "input",
        resize
    );

    resize();
};