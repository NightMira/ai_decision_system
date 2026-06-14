// js/pages/login.js
import { authService } from '../modules/auth.js';
import { ui } from '../modules/ui.js';

class LoginPage {
    static init() {
        this.form = $('#login-form');
        this.messageElement = $('#login-message');
        this.bindEvents();
    }
    
    static bindEvents() {
        this.form.on('submit', async (e) => {
            e.preventDefault();
            await this.handleSubmit();
        });
    }
    
    static async handleSubmit() {
        const username = $('#username').val().trim();
        const password = $('#password').val();
        
        if (!username || !password) {
            ui.showMessage(this.messageElement, 'Please fill in all fields');
            return;
        }
        
        // Show loading state
        const submitBtn = this.form.find('button[type="submit"]');
        const originalText = submitBtn.text();
        submitBtn.prop('disabled', true).text('Logging in...');
        
        const result = await authService.login(username, password);
        
        // Reset button state
        submitBtn.prop('disabled', false).text(originalText);
        
        if (result.success) {
            ui.redirectTo('/');
        } else {
            ui.showMessage(this.messageElement, result.error);
        }
    }
}

// Initialize when DOM is ready
$(document).ready(() => {
    LoginPage.init();
});