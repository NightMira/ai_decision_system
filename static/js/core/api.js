const DEFAULT_HEADERS = {
    "X-Requested-With": "XMLHttpRequest",
    "Content-Type": "application/json",
};

const getCsrfToken = () => {
    const token = document.querySelector(
        "[name=csrfmiddlewaretoken]"
    );

    return token ? token.value : "";
};

const buildHeaders = (
    headers = {}
) => {
    return {
        ...DEFAULT_HEADERS,
        "X-CSRFToken": getCsrfToken(),
        ...headers,
    };
};

const handleResponse = async (
    response
) => {
    const contentType =
        response.headers.get("content-type");

    const isJson =
        contentType &&
        contentType.includes(
            "application/json"
        );

    const data = isJson
        ? await response.json()
        : await response.text();

    if (!response.ok) {
        throw {
            status: response.status,
            data,
        };
    }

    return data;
};

export const api = {
    async get(
        url,
        options = {}
    ) {
        const response = await fetch(url, {
            method: "GET",
            headers: buildHeaders(
                options.headers
            ),
        });

        return handleResponse(response);
    },

    async post(
        url,
        body = {},
        options = {}
    ) {
        const response = await fetch(url, {
            method: "POST",
            headers: buildHeaders(
                options.headers
            ),
            body: JSON.stringify(body),
        });

        return handleResponse(response);
    },

    async put(
        url,
        body = {},
        options = {}
    ) {
        const response = await fetch(url, {
            method: "PUT",
            headers: buildHeaders(
                options.headers
            ),
            body: JSON.stringify(body),
        });

        return handleResponse(response);
    },

    async delete(
        url,
        options = {}
    ) {
        const response = await fetch(url, {
            method: "DELETE",
            headers: buildHeaders(
                options.headers
            ),
        });

        return handleResponse(response);
    },
};