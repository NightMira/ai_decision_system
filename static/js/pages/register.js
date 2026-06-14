// js/pages/register.js
import { authService } from '../modules/auth.js';
import { ui } from '../modules/ui.js';

class RegisterPage {
    static init() {
        this.form = $('#register-form');
        this.messageElement = $('#register-message');
        this.bindEvents();
    }
    
    static bindEvents() {
        this.form.on('submit', async (e) => {
            e.preventDefault();
            await this.handleSubmit();
        });
    }
    
    static async handleSubmit() {
        const userData = {
            username: $('#reg-username').val().trim(),
            email: $('#reg-email').val().trim(),
            password: $('#reg-password').val(),
            password2: $('#reg-password2').val(),
        };
        
        // Basic validation
        if (!userData.username || !userData.email || !userData.password) {
            ui.showMessage(this.messageElement, 'Please fill in all fields');
            return;
        }
        
        if (userData.password !== userData.password2) {
            ui.showMessage(this.messageElement, 'Passwords do not match');
            return;
        }
        
        if (userData.password.length < 8) {
            ui.showMessage(this.messageElement, 'Password must be at least 8 characters');
            return;
        }
        
        // Show loading state
        const submitBtn = this.form.find('button[type="submit"]');
        const originalText = submitBtn.text();
        submitBtn.prop('disabled', true).text('Registering...');
        
        const result = await authService.register(userData);
        
        // Reset button state
        submitBtn.prop('disabled', false).text(originalText);
        
        if (result.success) {
            ui.showMessage(this.messageElement, result.message, 'success');
            setTimeout(() => ui.redirectTo('/login/'), 1500);
        } else {
            ui.showMessage(this.messageElement, result.error);
        }
    }
}

// Initialize when DOM is ready
$(document).ready(() => {
    RegisterPage.init();
});