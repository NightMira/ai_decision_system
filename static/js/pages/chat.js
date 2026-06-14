// js/pages/chat.js
import { chatService } from '../modules/chat.js';
import { authService } from '../modules/auth.js';

class ChatPage {
    static init() {
        if (!authService.isAuthenticated()) {
            window.location.href = '/login/';
            return;
        }
        
        this.chatList = $('#chat-list');
        this.messageInput = $('#message-input');
        this.sendBtn = $('#send-btn');
        
        this.bindEvents();
        this.startChat();
    }
    
    static bindEvents() {
        this.sendBtn.on('click', () => this.sendMessage());
        
        this.messageInput.on('keypress', (e) => {
            if (e.key === 'Enter') {
                this.sendMessage();
            }
        });
        
        // Cleanup on page unload
        $(window).on('beforeunload', () => {
            chatService.stopPolling();
        });
    }
    
    static startChat() {
        chatService.startPolling(this.chatList);
    }
    
    static async sendMessage() {
        const message = this.messageInput.val().trim();
        
        if (!message) return;
        
        // Clear input
        this.messageInput.val('');
        
        // Here you would typically send the message to the server
        console.log('Sending message:', message);
        
        // Reload chats after sending
        try {
            const chats = await chatService.loadChats();
            const ui = (await import('../modules/ui.js')).ui;
            ui.renderChats(this.chatList, chats);
        } catch (error) {
            console.error('Failed to refresh chats:', error);
        }
    }
}

// Initialize when DOM is ready
$(document).ready(() => {
    ChatPage.init();
});