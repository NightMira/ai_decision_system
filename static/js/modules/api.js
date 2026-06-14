// js/modules/api.js
import { CONFIG } from './config.js';
import { TokenStorage, UserStorage } from './storage.js';

class ApiClient {
    constructor() {
        this.baseURL = CONFIG.API_BASE_URL;
        this.refreshPromise = null;
    }
    
    async request(endpoint, options = {}) {
        const url = `${this.baseURL}${endpoint}`;
        const token = TokenStorage.getAccessToken();
        
        const headers = {
            'Content-Type': 'application/json',
            ...options.headers
        };
        
        if (token) {
            headers['Authorization'] = `Bearer ${token}`;
        }
        
        try {
            let response = await fetch(url, { ...options, headers });
            
            // Handle 401 - token expired
            if (response.status === 401 && token) {
                const refreshed = await this.refreshToken();
                if (refreshed) {
                    headers['Authorization'] = `Bearer ${TokenStorage.getAccessToken()}`;
                    response = await fetch(url, { ...options, headers });
                } else {
                    this.redirectToLogin();
                    throw new Error('Authentication failed');
                }
            }
            
            // Handle other errors
            if (!response.ok) {
                const error = await response.json().catch(() => ({}));
                throw new ApiError(response.status, error.detail || error.message || 'Request failed');
            }
            
            return await response.json();
        } catch (error) {
            if (error instanceof ApiError) throw error;
            throw new ApiError(0, error.message || 'Network error');
        }
    }
    
    async refreshToken() {
        // Prevent multiple refresh requests
        if (this.refreshPromise) {
            return this.refreshPromise;
        }
        
        const refresh = TokenStorage.getRefreshToken();
        if (!refresh) return false;
        
        this.refreshPromise = (async () => {
            try {
                const response = await fetch(
                    `${this.baseURL}${CONFIG.AUTH_ENDPOINTS.REFRESH}`,
                    {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ refresh })
                    }
                );
                
                if (response.ok) {
                    const data = await response.json();
                    TokenStorage.setTokens(data.access, data.refresh || refresh);
                    return true;
                }
                
                // Refresh failed - logout
                await this.logout(true);
                return false;
            } catch (error) {
                TokenStorage.removeTokens();
                return false;
            } finally {
                this.refreshPromise = null;
            }
        })();
        
        return this.refreshPromise;
    }
    
    async logout(silent = false) {
        const refresh = TokenStorage.getRefreshToken();
        
        if (refresh) {
            try {
                await this.request(CONFIG.AUTH_ENDPOINTS.LOGOUT, {
                    method: 'POST',
                    body: JSON.stringify({ refresh })
                });
            } catch (error) {
                console.error('Logout error:', error);
            }
        }
        
        TokenStorage.removeTokens();
        UserStorage.removeUser();
        
        if (!silent) {
            this.redirectToLogin();
        }
    }
    
    redirectToLogin() {
        window.location.href = '/login/';
    }
    
    // Convenience methods
    get(endpoint) {
        return this.request(endpoint);
    }
    
    post(endpoint, data) {
        return this.request(endpoint, {
            method: 'POST',
            body: JSON.stringify(data)
        });
    }
    
    put(endpoint, data) {
        return this.request(endpoint, {
            method: 'PUT',
            body: JSON.stringify(data)
        });
    }
    
    delete(endpoint) {
        return this.request(endpoint, { method: 'DELETE' });
    }
}

class ApiError extends Error {
    constructor(status, message) {
        super(message);
        this.status = status;
        this.name = 'ApiError';
    }
}

export const api = new ApiClient();
export { ApiError };