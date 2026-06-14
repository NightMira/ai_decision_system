// js/modules/storage.js
import { CONFIG } from './config.js';

class StorageManager {
    static setItem(key, value) {
        try {
            const serialized = JSON.stringify(value);
            localStorage.setItem(key, serialized);
        } catch (error) {
            console.error(`Storage set error for ${key}:`, error);
        }
    }
    
    static getItem(key, defaultValue = null) {
        try {
            const item = localStorage.getItem(key);
            return item ? JSON.parse(item) : defaultValue;
        } catch (error) {
            console.error(`Storage get error for ${key}:`, error);
            return defaultValue;
        }
    }
    
    static removeItem(key) {
        try {
            localStorage.removeItem(key);
        } catch (error) {
            console.error(`Storage remove error for ${key}:`, error);
        }
    }
    
    static clear() {
        try {
            localStorage.clear();
        } catch (error) {
            console.error('Storage clear error:', error);
        }
    }
}

export const TokenStorage = {
    setTokens(access, refresh) {
        StorageManager.setItem(CONFIG.STORAGE_KEYS.ACCESS_TOKEN_KEY, access);
        if (refresh) {
            StorageManager.setItem(CONFIG.STORAGE_KEYS.REFRESH_TOKEN_KEY, refresh);
        }
    },
    
    getAccessToken() {
        return StorageManager.getItem(CONFIG.STORAGE_KEYS.ACCESS_TOKEN_KEY);
    },
    
    getRefreshToken() {
        return StorageManager.getItem(CONFIG.STORAGE_KEYS.REFRESH_TOKEN_KEY);
    },
    
    removeTokens() {
        StorageManager.removeItem(CONFIG.STORAGE_KEYS.ACCESS_TOKEN_KEY);
        StorageManager.removeItem(CONFIG.STORAGE_KEYS.REFRESH_TOKEN_KEY);
        StorageManager.removeItem(CONFIG.STORAGE_KEYS.USER_DATA);
    },
    
    isAuthenticated() {
        const token = this.getAccessToken();
        if (!token) return false;
        
        try {
            const payload = JSON.parse(atob(token.split('.')[1]));
            const expiry = payload.exp * 1000;
            return Date.now() < expiry;
        } catch (e) {
            return false;
        }
    },
    
    getTokenPayload() {
        const token = this.getAccessToken();
        if (!token) return null;
        
        try {
            return JSON.parse(atob(token.split('.')[1]));
        } catch (e) {
            return null;
        }
    }
};

export const UserStorage = {
    setUser(user) {
        StorageManager.setItem(CONFIG.STORAGE_KEYS.USER_DATA, user);
    },
    
    getUser() {
        return StorageManager.getItem(CONFIG.STORAGE_KEYS.USER_DATA);
    },
    
    removeUser() {
        StorageManager.removeItem(CONFIG.STORAGE_KEYS.USER_DATA);
    }
};

export { StorageManager };