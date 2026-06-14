// js/module/confid.js

export const CONFIG = {
    API_BASE_URL: '/api/v1',
    AUTH_ENDPOINTS: {
        LOGIN: '/auth/login/',
        REGISTER: '/auth/register/',
        LOGOUT: '/auth/logout/',
        LoGOUT_ALL: '/auth/logout-all',
        REFRESH: '/auth/refresh/',
        SESSIONS: '/auth/sessions/',
    },
    CHAT_ENDPOINT: {
        LIST: '/chat/',
    },
    STORAGE_KEYS: {
        ACCESS_TOKEN_KEY: 'access_token',
        REFRESH_TOKEN_KEY: 'refresh_token',
        USER_DATA: 'user_data',
    },
    TOKEN: {
        REFRESH_INTERVAL: 25 * 60 * 1000,
        ACCESS_TOKEN_LIFETIME: 30 * 60 * 1000,
    },
}