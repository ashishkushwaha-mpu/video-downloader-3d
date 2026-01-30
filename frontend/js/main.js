/**
 * Main Application Logic
 * Handles UI interactions, form submission, and download workflow
 */

class VideoDownloaderApp {
    constructor() {
        this.isLoading = false;
        this.currentDownload = null;
        this.init();
    }

    init() {
        this.cacheElements();
        this.attachEventListeners();
        this.checkBackendConnection();
    }

    cacheElements() {
        // Input elements
        this.videoUrlInput = document.getElementById('video-url');
        this.downloadBtn = document.getElementById('download-btn');
        this.statusMessage = document.getElementById('status-message');

        // Modal elements
        this.infoBtn = document.getElementById('info-btn');
        this.infoModal = document.getElementById('info-modal');
        this.modalClose = document.getElementById('modal-close');

        // Alert modal
        this.alertModal = document.getElementById('alert-modal');
        this.alertClose = document.getElementById('alert-close');
        this.alertButton = document.getElementById('alert-button');
        this.alertIcon = document.getElementById('alert-icon');
        this.alertTitle = document.getElementById('alert-title');
        this.alertMessage = document.getElementById('alert-message');

        // Loading overlay
        this.loadingOverlay = document.getElementById('loading-overlay');
    }

    attachEventListeners() {
        // Download button
        this.downloadBtn.addEventListener('click', () => this.handleDownload());

        // Input field - allow download on Enter
        this.videoUrlInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.handleDownload();
        });

        // Clear status on input focus
        this.videoUrlInput.addEventListener('focus', () => {
            this.statusMessage.textContent = '';
        });

        // Info button
        this.infoBtn.addEventListener('click', () => this.openInfoModal());
        this.modalClose.addEventListener('click', () => this.closeInfoModal());

        // Alert modal
        this.alertClose.addEventListener('click', () => this.closeAlert());
        this.alertButton.addEventListener('click', () => this.closeAlert());

        // Close modals on backdrop click
        this.infoModal.addEventListener('click', (e) => {
            if (e.target === this.infoModal) this.closeInfoModal();
        });

        this.alertModal.addEventListener('click', (e) => {
            if (e.target === this.alertModal) this.closeAlert();
        });

        // Prevent loading if backend unavailable
        this.loadingOverlay.addEventListener('click', (e) => {
            e.preventDefault();
        });
    }

    async handleDownload() {
        const url = this.videoUrlInput.value.trim();

        // Validation
        if (!url) {
            this.showStatus('Please paste a video URL', 'warning');
            animController.shakeElement(this.videoUrlInput);
            return;
        }

        if (!this.isValidURL(url)) {
            this.showStatus('Please enter a valid URL', 'error');
            animController.shakeElement(this.videoUrlInput);
            return;
        }

        // Proceed with download
        await this.downloadVideo(url);
    }

    async downloadVideo(url) {
        if (this.isLoading) return;

        this.isLoading = true;
        this.downloadBtn.disabled = true;
        animController.showLoader();
        this.showStatus('Processing... This may take a moment', 'info');

        try {
            // Check if backend is available
            const isAvailable = await apiClient.isBackendAvailable();
            if (!isAvailable) {
                throw new Error('Backend server is not available. Please check your connection.');
            }

            // Make download request
            const result = await apiClient.downloadVideo(url);

            if (result.status === 'success') {
                this.showStatus('✓ Download ready!', 'success');
                animController.hideLoader();

                // Wait a moment before showing download alert
                setTimeout(() => {
                    this.showDownloadAlert(result);
                }, 500);
            } else {
                throw new Error(result.message || 'Download failed');
            }
        } catch (error) {
            animController.hideLoader();
            console.error('Download error:', error);

            const errorMessage = error.message.includes('500')
                ? 'Download service is currently unavailable'
                : error.message;

            this.showStatus(`Error: ${errorMessage}`, 'error');
            animController.shakeElement(this.downloadBtn);
            this.showErrorAlert(errorMessage);
        } finally {
            this.isLoading = false;
            this.downloadBtn.disabled = false;
        }
    }

    showDownloadAlert(result) {
        this.alertIcon.textContent = '✓';
        this.alertTitle.textContent = 'Download Ready!';
        this.alertMessage.innerHTML = `
            <strong>Filename:</strong> ${result.filename}<br>
            <strong>Size:</strong> ${result.size}<br>
            <br>
            <p style="font-size: 0.9rem; color: var(--text-tertiary);">
                Click the button below to download your video. 
                The file will expire in 1 hour.
            </p>
        `;

        this.alertButton.textContent = '⬇️ Download Now';
        this.alertButton.onclick = () => {
            this.initiateDownload(result.filename);
            this.closeAlert();
        };

        animController.showModal('alert-modal');
        animController.animateSuccess(this.alertIcon);
    }

    showErrorAlert(message) {
        this.alertIcon.textContent = '✕';
        this.alertTitle.textContent = 'Oops! Something went wrong';
        this.alertMessage.textContent = message;
        this.alertButton.textContent = 'OK';
        this.alertButton.onclick = () => this.closeAlert();

        animController.showModal('alert-modal');
    }

    async initiateDownload(filename) {
        try {
            animController.showLoader();
            const blob = await apiClient.downloadFile(filename);
            APIClient.downloadBlob(blob, filename);
            animController.hideLoader();
            this.showStatus('✓ Download completed!', 'success');

            // Clear input
            this.videoUrlInput.value = '';
        } catch (error) {
            animController.hideLoader();
            console.error('File download error:', error);
            this.showStatus('Error downloading file', 'error');
            this.showErrorAlert(error.message);
        }
    }

    showStatus(message, type = 'info') {
        if (animController) {
            animController.showStatusMessage(message, type);
        } else {
            this.statusMessage.textContent = message;
            this.statusMessage.className = `status-message ${type}`;
        }
    }

    openInfoModal() {
        if (animController) {
            animController.showModal('info-modal');
            animController.animateTextEntrance('.modal-body h3, .modal-body h4, .modal-body p');
        } else {
            this.infoModal.classList.add('active');
        }
    }

    closeInfoModal() {
        if (animController) {
            animController.hideModal('info-modal');
        } else {
            this.infoModal.classList.remove('active');
        }
    }

    closeAlert() {
        if (animController) {
            animController.hideModal('alert-modal');
        } else {
            this.alertModal.classList.remove('active');
        }
    }

    isValidURL(string) {
        try {
            new URL(string);
            return true;
        } catch (_) {
            return false;
        }
    }

    async checkBackendConnection() {
        try {
            const isAvailable = await apiClient.isBackendAvailable();
            if (!isAvailable) {
                console.warn('Backend server is not available');
                this.showStatus('⚠️ Backend not available - check console', 'warning');
            }
        } catch (error) {
            console.warn('Backend connection check failed:', error);
        }
    }
}

// Initialize app when DOM is ready
let app;
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
        app = new VideoDownloaderApp();
    });
} else {
    app = new VideoDownloaderApp();
}
