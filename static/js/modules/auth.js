// js/modules/auth.js
import { CONFIG } from './config.js';
import { TokenStorage, UserStorage } from './storage.js';
import { api } from './api.js';

class AuthService {
    constructor() {
        this.refreshTimer = null;
    }
    
    async login(username, password) {
        try {
            const data = await fetch('/api/v1/auth/login/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ username, password })
            }).then(res => {
                if (!res.ok) {
                    return res.json().then(err => {
                        throw new Error(err.detail || 'Login failed');
                    });
                }
                return res.json();
            });
            
            TokenStorage.setTokens(data.access, data.refresh);
            UserStorage.setUser(data.user);
            this.startTokenRefreshTimer();
            
            return {
                success: true,
                user: data.user
            };
        } catch (error) {
            return {
                success: false,
                error: error.message || 'Login failed'
            };
        }
    }
    
    async register(userData) {
        try {
            const data = await api.post(CONFIG.AUTH_ENDPOINTS.REGISTER, userData);
            return {
                success: true,
                message: 'Registration successful!',
                user: data.user
            };
        } catch (error) {
            return {
                success: false,
                error: error.message || 'Registration failed'
            };
        }
    }
    
    async logout() {
        await api.logout();
    }
    
    async logoutAll() {
        try {
            await api.post(CONFIG.AUTH_ENDPOINTS.LOGOUT_ALL, {});
            TokenStorage.removeTokens();
            UserStorage.removeUser();
            window.location.href = '/login/';
            return { success: true };
        } catch (error) {
            return {
                success: false,
                error: error.message || 'Failed to logout from all devices'
            };
        }
    }
    
    // async getProfile() {
    //     return api.get(CONFIG.AUTH_ENDPOINTS.PROFILE);
    // }
    
    // async updateProfile(userData) {
    //     return api.put(CONFIG.AUTH_ENDPOINTS.PROFILE, userData);
    // }
    
    async getSessions() {
        return api.get(CONFIG.AUTH_ENDPOINTS.SESSIONS);
    }
    
    isAuthenticated() {
        return TokenStorage.isAuthenticated();
    }
    
    getCurrentUser() {
        return UserStorage.getUser();
    }
    
    startTokenRefreshTimer() {
        this.stopTokenRefreshTimer();
        
        this.refreshTimer = setInterval(async () => {
            if (this.isAuthenticated()) {
                const refreshed = await api.refreshToken();
                if (!refreshed) {
                    this.stopTokenRefreshTimer();
                    window.location.href = '/login/';
                }
            } else {
                this.stopTokenRefreshTimer();
            }
        }, CONFIG.TOKEN.REFRESH_INTERVAL);
    }
    
    stopTokenRefreshTimer() {
        if (this.refreshTimer) {
            clearInterval(this.refreshTimer);
            this.refreshTimer = null;
        }
    }
}

export const authService = new AuthService();