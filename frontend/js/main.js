/**
 * Main Application Logic
 * Handles UI interactions, form submission, and download workflow
 */

class VideoDownloaderApp {
    constructor() {
        this.isLoading = false;
        this.currentDownload = null;
        this.selectedVideoFormat = null;
        this.selectedAudioFormat = null;
        this.audioOnlyDownload = false;
        this.qualitySelected = false;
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
        this.optionsBtn = document.getElementById('options-btn');
        this.statusMessage = document.getElementById('status-message');

        // Quality panel elements
        this.qualityPanel = document.getElementById('quality-panel');
        this.closePanel = document.getElementById('close-panel');
        this.videoQualityList = document.getElementById('video-quality-list');
        this.audioQualityList = document.getElementById('audio-quality-list');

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

        // Options button
        this.optionsBtn.addEventListener('click', () => this.handleGetOptions());
        
        // Close panel
        this.closePanel.addEventListener('click', () => this.closeQualityPanel());
        this.qualityPanel.addEventListener('click', (e) => {
            // Only close if clicking the backdrop (::before pseudo-element or direct on panel bg)
            if (e.target === this.qualityPanel && !e.target.closest('.quality-content')) {
                this.closeQualityPanel();
            }
        });

        // Input field - allow download on Enter
        this.videoUrlInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.handleGetOptions();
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

        // Check if quality is selected
        if (!this.qualitySelected) {
            this.showStatus('Please select a quality first', 'warning');
            animController.shakeElement(this.downloadBtn);
            return;
        }

        // Proceed with download
        await this.downloadVideo(url);
    }

    async handleGetOptions() {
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

        // Get video options
        await this.getVideoOptions(url);
    }

    async getVideoOptions(url) {
        if (this.isLoading) return;

        this.isLoading = true;
        this.optionsBtn.disabled = true;
        animController.showLoader();
        this.showStatus('Fetching video information...', 'info');

        try {
            // Check if backend is available
            const isAvailable = await apiClient.isBackendAvailable();
            if (!isAvailable) {
                throw new Error('Backend server is not available. Please check your connection.');
            }

            // Get video info
            const result = await apiClient.getVideoInfo(url);

            if (result.status === 'success') {
                this.showStatus('✓ Video options loaded!', 'success');
                animController.hideLoader();

                // Display quality options
                this.displayQualityOptions(result);
                this.openQualityPanel();
            } else {
                throw new Error(result.message || 'Failed to get video options');
            }
        } catch (error) {
            animController.hideLoader();
            console.error('Video info error:', error);

            const errorMessage = error.message.includes('500')
                ? 'Service is currently unavailable'
                : error.message;

            this.showStatus(`Error: ${errorMessage}`, 'error');
            animController.shakeElement(this.optionsBtn);
            this.showErrorAlert(errorMessage);
        } finally {
            this.isLoading = false;
            this.optionsBtn.disabled = false;
        }
    }

    displayQualityOptions(videoInfo) {
        // Store current video info for download
        this.currentVideoInfo = videoInfo;
        this.qualitySelected = false;
        this.selectedVideoFormat = null;
        this.selectedAudioFormat = null;
        this.audioOnlyDownload = false;

        // Clear lists
        this.videoQualityList.innerHTML = '';
        this.audioQualityList.innerHTML = '';

        // Update download button state
        this.updateDownloadButtonState();

        // Display video qualities
        if (videoInfo.video_formats && videoInfo.video_formats.length > 0) {
            videoInfo.video_formats.forEach((format, index) => {
                const button = document.createElement('button');
                button.className = 'quality-item';
                button.type = 'button';
                button.setAttribute('data-quality-type', 'video');
                button.setAttribute('data-format-id', format.format_id);
                button.innerHTML = `
                    <span class="quality-item-label">${format.quality}</span>
                    <span class="quality-item-size">${format.filesize_str}</span>
                `;
                
                button.addEventListener('click', (e) => {
                    e.preventDefault();
                    e.stopPropagation();
                    this.selectQuality('video', format, button);
                });
                
                this.videoQualityList.appendChild(button);
            });
        } else {
            this.videoQualityList.innerHTML = '<div class="quality-loading">No video formats available</div>';
        }

        // Display audio options
        if (videoInfo.audio_formats && videoInfo.audio_formats.length > 0) {
            // Add audio-only download option first
            const audioOnlyBtn = document.createElement('button');
            audioOnlyBtn.className = 'quality-item';
            audioOnlyBtn.type = 'button';
            audioOnlyBtn.setAttribute('data-quality-type', 'audio-only');
            audioOnlyBtn.innerHTML = `
                <span class="quality-item-label">🎵 Best Audio</span>
                <span class="quality-item-size">Auto</span>
            `;
            audioOnlyBtn.addEventListener('click', (e) => {
                e.preventDefault();
                e.stopPropagation();
                this.selectQuality('audio-only', { ext: 'best' }, audioOnlyBtn);
            });
            this.audioQualityList.appendChild(audioOnlyBtn);

            // Add individual audio formats
            videoInfo.audio_formats.forEach((format, index) => {
                const button = document.createElement('button');
                button.className = 'quality-item';
                button.type = 'button';
                button.setAttribute('data-quality-type', 'audio');
                button.setAttribute('data-format-id', format.format_id);
                button.innerHTML = `
                    <span class="quality-item-label">🎵 ${format.ext.toUpperCase()}</span>
                    <span class="quality-item-size">${format.filesize_str}</span>
                `;
                button.addEventListener('click', (e) => {
                    e.preventDefault();
                    e.stopPropagation();
                    this.selectQuality('audio', format, button);
                });
                this.audioQualityList.appendChild(button);
            });
        } else {
            this.audioQualityList.innerHTML = '<div class="quality-loading">No audio formats available</div>';
        }
    }

    selectQuality(type, format, buttonElement) {
        // Remove selected class from all items in both lists
        document.querySelectorAll('.quality-item').forEach(btn => {
            btn.classList.remove('selected');
        });

        // Add selected class to clicked button
        buttonElement.classList.add('selected');

        // Update state based on type
        if (type === 'video') {
            this.selectedVideoFormat = format;
            this.selectedAudioFormat = null;
            this.audioOnlyDownload = false;
        } else if (type === 'audio') {
            this.selectedAudioFormat = format;
            this.selectedVideoFormat = null;
            this.audioOnlyDownload = false;
        } else if (type === 'audio-only') {
            this.audioOnlyDownload = true;
            this.selectedAudioFormat = null;
            this.selectedVideoFormat = null;
        }

        // Mark as selected
        this.qualitySelected = true;
        
        // Update button state
        this.updateDownloadButtonState();
        
        this.showStatus(`✓ ${type === 'video' ? format.quality : 'Audio'} selected`, 'success');
    }

    updateDownloadButtonState() {
        if (this.qualitySelected) {
            this.downloadBtn.disabled = false;
            this.downloadBtn.style.opacity = '1';
            this.downloadBtn.style.cursor = 'pointer';
        } else {
            this.downloadBtn.disabled = true;
            this.downloadBtn.style.opacity = '0.5';
            this.downloadBtn.style.cursor = 'not-allowed';
        }
    }

    openQualityPanel() {
        this.qualityPanel.classList.add('active');
    }

    closeQualityPanel() {
        this.qualityPanel.classList.remove('active');
    }

    async downloadVideo(url) {
        if (this.isLoading) return;

        this.isLoading = true;
        this.downloadBtn.disabled = true;
        animController.showLoader();
        this.showStatus('Starting download... Please wait', 'info');

        try {
            // Check if backend is available
            const isAvailable = await apiClient.isBackendAvailable();
            if (!isAvailable) {
                throw new Error('Backend server is not available. Please check your connection.');
            }

            // Prepare format ID based on selected quality
            let formatId = null;
            let audioOnly = false;

            if (this.selectedVideoFormat) {
                formatId = this.selectedVideoFormat.format_id;
            } else if (this.selectedAudioFormat) {
                formatId = this.selectedAudioFormat.format_id;
            } else if (this.audioOnlyDownload) {
                audioOnly = true;
            }

            this.showStatus(`Downloading... This may take a moment`, 'info');

            // Use direct download endpoint - streams file to browser
            const result = await apiClient.downloadDirect(url, formatId, audioOnly);

            if (result.success) {
                animController.hideLoader();
                this.showStatus('✓ Preparing download...', 'success');

                // Trigger browser download
                setTimeout(() => {
                    this.triggerFileDownload(result.blob, result.filename);
                    this.showStatus('✓ Download completed!', 'success');
                    
                    // Reset form
                    setTimeout(() => {
                        this.videoUrlInput.value = '';
                        this.qualityPanel.classList.remove('active');
                        this.qualitySelected = false;
                        this.updateDownloadButtonState();
                        this.selectedVideoFormat = null;
                        this.selectedAudioFormat = null;
                        this.statusMessage.textContent = '';
                    }, 1500);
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

    triggerFileDownload(blob, filename) {
        /**
         * Direct local download - works on mobile and desktop
         * Uses Blob URL to trigger native browser download
         */
        try {
            const url = window.URL.createObjectURL(blob);
            const link = document.createElement('a');
            link.href = url;
            link.download = filename;
            
            // For mobile compatibility
            if (navigator.userAgent.match(/iPhone|iPad|iPod|Android/i)) {
                // Mobile: open in new tab/window
                link.target = '_blank';
            }
            
            document.body.appendChild(link);
            link.click();
            
            // Cleanup
            setTimeout(() => {
                document.body.removeChild(link);
                window.URL.revokeObjectURL(url);
            }, 100);
            
            console.log(`✓ Download initiated: ${filename}`);
        } catch (error) {
            console.error('Error triggering download:', error);
            throw new Error('Failed to trigger file download');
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

    showErrorAlert(message) {
        this.alertIcon.textContent = '✕';
        this.alertTitle.textContent = 'Oops! Something went wrong';
        this.alertMessage.textContent = message;
        this.alertButton.textContent = 'OK';
        this.alertButton.onclick = () => this.closeAlert();

        if (animController) {
            animController.showModal('alert-modal');
        } else {
            this.alertModal.classList.add('active');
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
