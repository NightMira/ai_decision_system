// js/pages/profile.js
import { authService } from '../modules/auth.js';
import { ui } from '../modules/ui.js';

class ProfilePage {
    static init() {
        if (!authService.isAuthenticated()) {
            window.location.href = '/login/';
            return;
        }
        
        this.profileInfo = $('#profile-info');
        this.sessionsList = $('#sessions-list');
        
        this.loadProfile();
        this.loadSessions();
    }
    
    static async loadProfile() {
        try {
            ui.showLoading(this.profileInfo);
            const user = await authService.getProfile();
            ui.renderProfile(this.profileInfo, user);
        } catch (error) {
            ui.showMessage(this.profileInfo, 'Failed to load profile');
        }
    }
    
    static async loadSessions() {
        try {
            ui.showLoading(this.sessionsList);
            const sessions = await authService.getSessions();
            ui.renderSessions(this.sessionsList, sessions);
        } catch (error) {
            ui.showMessage(this.sessionsList, 'Failed to load sessions');
        }
    }
}

// Initialize when DOM is ready
$(document).ready(() => {
    ProfilePage.init();
});