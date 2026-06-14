// js/modules/chat.js
import { CONFIG } from './config.js';
import { api } from './api.js';
import { ui } from './ui.js';

class ChatService {
    constructor() {
        this.pollingInterval = null;
        this.POLLING_DELAY = 30000; // 30 seconds
    }
    
    async loadChats() {
        try {
            const data = await api.get(CONFIG.CHAT_ENDPOINTS.LIST);
            return data.chats;
        } catch (error) {
            console.error('Failed to load chats:', error);
            throw error;
        }
    }
    
    startPolling(container) {
        this.stopPolling();
        
        const loadAndRender = async () => {
            try {
                const chats = await this.loadChats();
                ui.renderChats(container, chats);
            } catch (error) {
                // Silently handle polling errors
            }
        };
        
        // Initial load
        loadAndRender();
        
        // Set up polling
        this.pollingInterval = setInterval(loadAndRender, this.POLLING_DELAY);
    }
    
    stopPolling() {
        if (this.pollingInterval) {
            clearInterval(this.pollingInterval);
            this.pollingInterval = null;
        }
    }
}

export const chatService = new ChatService();