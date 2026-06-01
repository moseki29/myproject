/**
 * Offline Manager
 * Handles offline detection, local storage of study sessions, and sync management
 */

class OfflineManager {
    constructor() {
        this.isOnline = navigator.onLine;
        this.db = null;
        this.syncInProgress = false;
        this.pendingSessionsCount = 0;
        this.initializeDB();
        this.setupEventListeners();
        this.setupServiceWorkerListener();
        this.initializeUI();
    }

    // Initialize IndexedDB
    async initializeDB() {
        return new Promise((resolve, reject) => {
            const request = indexedDB.open('StudyAssistantDB', 1);

            request.onerror = () => {
                console.error('IndexedDB error:', request.error);
                reject(request.error);
            };

            request.onsuccess = () => {
                this.db = request.result;
                console.log('IndexedDB initialized');
                this.updatePendingSessionsCount();
                resolve(this.db);
            };

            request.onupgradeneeded = (event) => {
                const db = event.target.result;

                if (!db.objectStoreNames.contains('pendingSessions')) {
                    const store = db.createObjectStore('pendingSessions', { 
                        keyPath: 'id', 
                        autoIncrement: true 
                    });
                    store.createIndex('synced', 'synced', { unique: false });
                    store.createIndex('timestamp', 'timestamp', { unique: false });
                    console.log('Created pending sessions store');
                }
            };
        });
    }

    // Setup online/offline event listeners
    setupEventListeners() {
        window.addEventListener('online', () => this.handleOnline());
        window.addEventListener('offline', () => this.handleOffline());
    }

    // Handle going online
    async handleOnline() {
        console.log('App is now ONLINE');
        this.isOnline = true;
        this.updateOfflineIndicator();
        
        // Show notification
        this.showNotification('🟢 Connection restored! Syncing data...', 'info');
        
        // Attempt to sync sessions
        await this.syncPendingSessions();
    }

    // Handle going offline
    handleOffline() {
        console.log('App is now OFFLINE');
        this.isOnline = false;
        this.updateOfflineIndicator();
        
        // Show notification
        this.showNotification('🔴 You are offline. Study sessions will be saved locally and synced when online.', 'warning');
    }

    // Setup Service Worker communication
    setupServiceWorkerListener() {
        if ('serviceWorker' in navigator && 'caches' in window) {
            navigator.serviceWorker.controller?.postMessage({
                type: 'INIT'
            });

            navigator.serviceWorker.addEventListener('message', (event) => {
                if (event.data.type === 'SYNC_COMPLETE') {
                    console.log(`Sync complete: ${event.data.successCount} synced, ${event.data.failedCount} failed`);
                    this.handleSyncComplete(event.data);
                }
            });
        }
    }

    // Initialize UI elements
    initializeUI() {
        this.createOfflineIndicator();
        this.createSyncStatusDisplay();
        this.updateOfflineIndicator();
    }

    // Create offline indicator in header
    createOfflineIndicator() {
        let indicator = document.getElementById('offline-indicator');
        
        if (!indicator) {
            const header = document.querySelector('header');
            if (header) {
                indicator = document.createElement('div');
                indicator.id = 'offline-indicator';
                indicator.className = 'offline-indicator online';
                indicator.innerHTML = `
                    <span class="indicator-dot"></span>
                    <span class="indicator-text">Online</span>
                `;
                header.style.borderBottom = '3px solid #27ae60';
                header.appendChild(indicator);
            }
        }
    }

    // Create sync status display
    createSyncStatusDisplay() {
        let syncStatus = document.getElementById('sync-status');
        
        if (!syncStatus) {
            const container = document.querySelector('.container');
            if (container) {
                syncStatus = document.createElement('div');
                syncStatus.id = 'sync-status';
                syncStatus.className = 'sync-status hidden';
                syncStatus.innerHTML = `
                    <div class="sync-status-content">
                        <span class="sync-icon">⏳</span>
                        <span class="sync-text">Syncing <span id="sync-count">0</span> sessions...</span>
                    </div>
                `;
                container.insertBefore(syncStatus, container.firstChild);
            }
        }
    }

    // Update offline indicator
    updateOfflineIndicator() {
        const indicator = document.getElementById('offline-indicator');
        
        if (indicator) {
            if (this.isOnline) {
                indicator.className = 'offline-indicator online';
                indicator.innerHTML = `
                    <span class="indicator-dot"></span>
                    <span class="indicator-text">Online</span>
                `;
            } else {
                indicator.className = 'offline-indicator offline';
                indicator.innerHTML = `
                    <span class="indicator-dot"></span>
                    <span class="indicator-text">Offline</span>
                `;
            }
        }
    }

    // Queue a study session for offline storage
    async queueStudySession(sessionData) {
        if (!this.db) {
            await this.initializeDB();
        }

        return new Promise((resolve, reject) => {
            const transaction = this.db.transaction(['pendingSessions'], 'readwrite');
            const store = transaction.objectStore('pendingSessions');

            const sessionToStore = {
                ...sessionData,
                timestamp: new Date().toISOString(),
                synced: false,
                attempts: 0
            };

            const request = store.add(sessionToStore);

            request.onerror = () => {
                console.error('Failed to queue session:', request.error);
                reject(request.error);
            };

            request.onsuccess = () => {
                console.log('Study session queued locally (ID:', request.result, ')');
                this.updatePendingSessionsCount();
                resolve(request.result);
            };

            transaction.oncomplete = () => {
                this.showNotification('📝 Session saved offline. Will sync when online.', 'info');
            };
        });
    }

    // Sync pending sessions with server
    async syncPendingSessions() {
        if (this.syncInProgress || !this.isOnline) {
            console.log('Sync skipped: inProgress=' + this.syncInProgress + ', isOnline=' + this.isOnline);
            return;
        }

        this.syncInProgress = true;
        this.showSyncStatus(true);

        try {
            const sessions = await this.getPendingSessions();

            if (sessions.length === 0) {
                console.log('No sessions to sync');
                this.showSyncStatus(false);
                this.syncInProgress = false;
                return;
            }

            console.log(`Syncing ${sessions.length} pending sessions`);
            const response = await fetch('/sync-sessions', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ sessions: sessions })
            });

            if (response.ok) {
                const result = await response.json();
                console.log('Sync successful:', result);

                // Mark sessions as synced
                await this.markSessionsAsSynced(result.synced_ids || []);

                this.showNotification(
                    `✅ Synced ${result.synced_ids ? result.synced_ids.length : sessions.length} study sessions!`,
                    'success'
                );

                // Reload analytics
                if (window.loadAnalytics) {
                    window.loadAnalytics();
                }
            } else {
                const error = await response.json();
                throw new Error(error.error || 'Sync failed');
            }
        } catch (error) {
            console.error('Sync error:', error);
            this.showNotification(`❌ Sync failed: ${error.message}`, 'error');
        } finally {
            this.showSyncStatus(false);
            this.syncInProgress = false;
            this.updatePendingSessionsCount();
        }
    }

    // Get pending sessions from IndexedDB
    getPendingSessions() {
        return new Promise((resolve, reject) => {
            const transaction = this.db.transaction(['pendingSessions'], 'readonly');
            const store = transaction.objectStore('pendingSessions');
            const request = store.getAll();

            request.onerror = () => {
                reject(request.error);
            };

            request.onsuccess = () => {
                // Filter out already synced sessions
                const pending = request.result.filter(s => !s.synced);
                resolve(pending);
            };
        });
    }

    // Mark sessions as synced
    async markSessionsAsSynced(syncedIds) {
        return new Promise((resolve, reject) => {
            const transaction = this.db.transaction(['pendingSessions'], 'readwrite');
            const store = transaction.objectStore('pendingSessions');

            syncedIds.forEach(id => {
                const getRequest = store.get(id);
                getRequest.onsuccess = () => {
                    const session = getRequest.result;
                    if (session) {
                        session.synced = true;
                        store.put(session);
                    }
                };
            });

            transaction.onerror = () => reject(transaction.error);
            transaction.oncomplete = () => {
                console.log(`Marked ${syncedIds.length} sessions as synced`);
                resolve();
            };
        });
    }

    // Update pending sessions count
    async updatePendingSessionsCount() {
        if (!this.db) return;

        const sessions = await this.getPendingSessions();
        this.pendingSessionsCount = sessions.length;
        console.log(`Pending sessions: ${this.pendingSessionsCount}`);
    }

    // Show/hide sync status
    showSyncStatus(show) {
        const syncStatus = document.getElementById('sync-status');
        if (syncStatus) {
            if (show) {
                syncStatus.classList.remove('hidden');
                document.getElementById('sync-count').textContent = this.pendingSessionsCount;
            } else {
                syncStatus.classList.add('hidden');
            }
        }
    }

    // Show notification
    showNotification(message, type = 'info') {
        const container = document.querySelector('.container');
        if (!container) return;

        const alert = document.createElement('div');
        alert.className = `alert alert-${type}`;
        alert.textContent = message;
        alert.style.animation = 'slideIn 0.3s ease-out';
        
        container.insertBefore(alert, container.firstChild);

        setTimeout(() => {
            alert.style.animation = 'slideOut 0.3s ease-out';
            setTimeout(() => alert.remove(), 300);
        }, 5000);
    }

    // Handle sync completion from Service Worker
    handleSyncComplete(data) {
        const message = `✅ Synced ${data.successCount} sessions` + 
                       (data.failedCount > 0 ? ` (${data.failedCount} failed)` : '');
        this.showNotification(message, data.failedCount === 0 ? 'success' : 'warning');
        
        this.updatePendingSessionsCount();
        
        if (window.loadAnalytics) {
            window.loadAnalytics();
        }
    }

    // Manual sync trigger
    async manualSync() {
        if (!this.isOnline) {
            this.showNotification('Cannot sync while offline', 'warning');
            return;
        }
        
        await this.syncPendingSessions();
    }

    // Check if we're offline
    checkOfflineStatus() {
        return !this.isOnline;
    }

    // Get pending sessions for UI display
    async getPendingSessionsForUI() {
        return this.getPendingSessions();
    }
}

// Initialize offline manager when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.offlineManager = new OfflineManager();
    console.log('Offline Manager initialized');
});

// Wrapper function to log study sessions with offline support
async function logStudySessionWithOfflineSupport(formData) {
    try {
        const response = await fetch('/study-session', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(formData)
        });

        if (response.ok) {
            return await response.json();
        } else {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
    } catch (error) {
        // If offline or network error, queue locally
        if (!window.offlineManager.isOnline || error instanceof TypeError) {
            console.log('Offline or network error, queuing session locally');
            await window.offlineManager.queueStudySession(formData);
            return { offline: true, message: 'Session queued offline' };
        }
        throw error;
    }
}
