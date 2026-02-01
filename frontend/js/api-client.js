/**
 * API Client
 * Handles communication with the backend API
 */

class APIClient {
    constructor(baseURL = 'http://localhost:8000') {
        this.baseURL = baseURL;
        this.timeout = 300000; // 5 minutes
    }

    /**
     * Download video from URL
     * @param {string} url - Video URL to download
     * @returns {Promise} Download result
     */
    async downloadVideo(url) {
        try {
            const response = await fetch(`${this.baseURL}/api/download`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ url }),
                timeout: this.timeout
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail?.message || data.message || 'Download failed');
            }

            return data;
        } catch (error) {
            throw new Error(error.message || 'Failed to connect to server');
        }
    }

    /**
     * Get video information and available formats
     * @param {string} url - Video URL
     * @returns {Promise} Video info with available formats
     */
    async getVideoInfo(url) {
        try {
            const response = await fetch(`${this.baseURL}/api/video-info`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ url }),
                timeout: this.timeout
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail?.message || data.message || 'Failed to get video info');
            }

            return data;
        } catch (error) {
            throw new Error(error.message || 'Failed to retrieve video information');
        }
    }

    /**
     * Direct stream download - file streams to browser for local download
     * @param {string} url - Video URL to download
     * @param {string} formatId - Format ID to download (optional)
     * @param {boolean} audioOnly - Download audio only (optional)
     * @returns {Promise} Download blob and filename
     */
    async downloadDirect(url, formatId = null, audioOnly = false) {
        try {
            const response = await fetch(`${this.baseURL}/api/download-direct`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ 
                    url, 
                    format_id: formatId,
                    audio_only: audioOnly 
                }),
                timeout: this.timeout
            });

            if (!response.ok) {
                const errorData = await response.json().catch(() => ({}));
                throw new Error(
                    errorData.detail?.message || 
                    errorData.message || 
                    `Download failed with status ${response.status}`
                );
            }

            // Get filename from response headers
            const contentDisposition = response.headers.get('content-disposition');
            let filename = 'download';
            if (contentDisposition) {
                const filenameMatch = contentDisposition.match(/filename="?([^"]*)"?/);
                if (filenameMatch) {
                    filename = filenameMatch[1];
                }
            }

            // Get file blob
            const blob = await response.blob();
            
            return {
                success: true,
                blob,
                filename,
                size: blob.size
            };
        } catch (error) {
            throw new Error(error.message || 'Failed to download file');
        }
    }

    /**
     * Get health status
     * @returns {Promise} Health status
     */
    async getHealth() {
        try {
            const response = await fetch(`${this.baseURL}/api/health`);
            return await response.json();
        } catch (error) {
            throw new Error('Health check failed');
        }
    }

    /**
     * Get API info
     * @returns {Promise} API information
     */
    async getInfo() {
        try {
            const response = await fetch(`${this.baseURL}/api/info`);
            return await response.json();
        } catch (error) {
            throw new Error('Failed to get API info');
        }
    }

    /**
     * Trigger browser download
     * @param {Blob} blob - File blob
     * @param {string} filename - Filename for download
     */
    static downloadBlob(blob, filename) {
        const url = window.URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = filename;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        window.URL.revokeObjectURL(url);
    }

    /**
     * Set base URL (useful for switching environments)
     * @param {string} url - New base URL
     */
    setBaseURL(url) {
        this.baseURL = url;
    }

    /**
     * Check if backend is reachable
     * @returns {Promise<boolean>}
     */
    async isBackendAvailable() {
        try {
            const health = await this.getHealth();
            return health.status === 'healthy';
        } catch {
            return false;
        }
    }
}

// Initialize API client
let apiClient;
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
        // Determine API URL based on environment
        const apiURL = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1'
            ? 'http://localhost:8000'
            : `${window.location.protocol}//${window.location.hostname}:8000`;
        
        apiClient = new APIClient(apiURL);
    });
} else {
    const apiURL = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1'
        ? 'http://localhost:8000'
        : `${window.location.protocol}//${window.location.hostname}:8000`;
    
    apiClient = new APIClient(apiURL);
}
