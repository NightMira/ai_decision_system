import { $, on } from "../core/dom.js";

export const initProfile = () => {
    initAvatarPreview();
};

const initAvatarPreview = () => {
    const input = $("#id_avatar");
    const avatar = $(
        ".profile-card-avatar"
    );

    if (!input || !avatar) {
        return;
    }

    on(input, "change", (event) => {
        const file =
            event.target.files?.[0];

        if (!file) {
            return;
        }

        const reader =
            new FileReader();

        reader.onload = (e) => {
            if (
                avatar.tagName ===
                "IMG"
            ) {
                avatar.src =
                    e.target.result;
            }
        };

        reader.readAsDataURL(file);
    });
};