// Service Worker for comprehensive offline support
const CACHE_NAME = 'study-assistant-v2';
const API_CACHE_NAME = 'study-assistant-api-v1';
const CRITICAL_PAGES = ['/', '/dashboard', '/templates/base.html', '/templates/dashboard.html'];
const STATIC_ASSETS = [
    '/static/style.css',
    '/static/app.js',
    '/static/offline-manager.js'
];

// Install event - Cache all essential assets
self.addEventListener('install', event => {
    event.waitUntil(
        Promise.all([
            caches.open(CACHE_NAME).then(cache => {
                console.log('Caching critical pages and static assets');
                return cache.addAll([...CRITICAL_PAGES, ...STATIC_ASSETS])
                    .catch(error => console.log('Some assets could not be cached:', error));
            })
        ])
    );
    self.skipWaiting();
});

// Activate event - Clean up old caches
self.addEventListener('activate', event => {
    event.waitUntil(
        caches.keys().then(cacheNames => {
            return Promise.all(
                cacheNames.map(cacheName => {
                    if (cacheName !== CACHE_NAME && cacheName !== API_CACHE_NAME) {
                        console.log('Deleting old cache:', cacheName);
                        return caches.delete(cacheName);
                    }
                })
            );
        }).then(() => self.clients.claim())
    );
});

// Fetch event - Intelligent caching strategy
self.addEventListener('fetch', event => {
    const url = new URL(event.request.url);

    // Skip non-GET requests (let them fail/succeed naturally)
    if (event.request.method !== 'GET') {
        return;
    }

    // API calls - Network first, fallback to cache
    if (url.pathname.startsWith('/api/') || url.pathname.startsWith('/study-session') || url.pathname.startsWith('/module') || url.pathname.startsWith('/timetable')) {
        event.respondWith(networkFirstStrategy(event.request));
    }
    // Static assets and pages - Cache first, fallback to network
    else if (url.pathname.startsWith('/static/') || CRITICAL_PAGES.includes(url.pathname)) {
        event.respondWith(cacheFirstStrategy(event.request));
    }
    // Other requests - Network first
    else {
        event.respondWith(networkFirstStrategy(event.request));
    }
});

// Network first strategy - good for API calls
async function networkFirstStrategy(request) {
    try {
        const networkResponse = await fetch(request);
        
        // Cache successful responses
        if (networkResponse && networkResponse.status === 200) {
            const responseToCache = networkResponse.clone();
            const cacheName = request.url.includes('/api/') || request.url.includes('/study-session') ? API_CACHE_NAME : CACHE_NAME;
            caches.open(cacheName).then(cache => {
                cache.put(request, responseToCache);
            });
        }
        
        return networkResponse;
    } catch (error) {
        console.log('Network request failed, trying cache:', request.url);
        const cachedResponse = await caches.match(request);
        
        if (cachedResponse) {
            return cachedResponse;
        }
        
        // Return offline page for navigation requests
        if (request.mode === 'navigate') {
            return caches.match('/');
        }
        
        // Return offline response for other requests
        return new Response('Offline - Resource not available', {
            status: 503,
            statusText: 'Service Unavailable',
            headers: new Headers({
                'Content-Type': 'text/plain'
            })
        });
    }
}

// Cache first strategy - good for static assets
async function cacheFirstStrategy(request) {
    const cachedResponse = await caches.match(request);
    
    if (cachedResponse) {
        return cachedResponse;
    }
    
    try {
        const networkResponse = await fetch(request);
        
        if (networkResponse && networkResponse.status === 200) {
            const responseToCache = networkResponse.clone();
            caches.open(CACHE_NAME).then(cache => {
                cache.put(request, responseToCache);
            });
        }
        
        return networkResponse;
    } catch (error) {
        console.log('Failed to fetch:', request.url);
        
        if (request.mode === 'navigate') {
            return caches.match('/');
        }
        
        return new Response('Offline - Resource not available', {
            status: 503,
            statusText: 'Service Unavailable'
        });
    }
}

// Message handler for manual cache updates
self.addEventListener('message', event => {
    if (event.data && event.data.type === 'SKIP_WAITING') {
        self.skipWaiting();
    }
    
    if (event.data && event.data.type === 'SYNC_NOW') {
        event.waitUntil(syncStudySessions());
    }
});

// Background sync for study sessions when back online
self.addEventListener('sync', event => {
    if (event.tag === 'sync-study-sessions') {
        event.waitUntil(syncStudySessions());
    }
});

// Sync study sessions from IndexedDB to server
async function syncStudySessions() {
    try {
        console.log('Starting background sync of study sessions');
        const db = await openIndexedDB();
        const sessions = await getAllPendingSessions(db);
        
        if (sessions.length === 0) {
            console.log('No pending sessions to sync');
            return;
        }
        
        console.log(`Syncing ${sessions.length} pending sessions`);
        
        // Try to sync all sessions
        const response = await fetch('/sync-sessions', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ sessions: sessions })
        });
        
        if (response.ok) {
            const result = await response.json();
            console.log('Sync successful, clearing local queue');
            
            // Clear synced sessions from IndexedDB
            await clearSyncedSessions(db, result.synced_ids || []);
            
            // Notify all clients about successful sync
            const clients = await self.clients.matchAll();
            clients.forEach(client => {
                client.postMessage({
                    type: 'SYNC_COMPLETE',
                    successCount: result.synced_ids ? result.synced_ids.length : sessions.length,
                    failedCount: result.failed_ids ? result.failed_ids.length : 0
                });
            });
        } else {
            console.error('Sync failed with status:', response.status);
        }
    } catch (error) {
        console.error('Sync failed:', error);
        // Retry sync on next connection
        throw error;
    }
}

// IndexedDB helper functions
function openIndexedDB() {
    return new Promise((resolve, reject) => {
        const request = indexedDB.open('StudyAssistantDB', 1);
        
        request.onerror = () => reject(request.error);
        request.onsuccess = () => {
            const db = request.result;
            resolve(db);
        };
        
        request.onupgradeneeded = (event) => {
            const db = event.target.result;
            
            // Create pending sessions store
            if (!db.objectStoreNames.contains('pendingSessions')) {
                const store = db.createObjectStore('pendingSessions', { keyPath: 'id', autoIncrement: true });
                store.createIndex('synced', 'synced', { unique: false });
                console.log('Created pendingSessions store');
            }
        };
    });
}

function getAllPendingSessions(db) {
    return new Promise((resolve, reject) => {
        const transaction = db.transaction(['pendingSessions'], 'readonly');
        const store = transaction.objectStore('pendingSessions');
        const request = store.getAll();
        
        request.onerror = () => reject(request.error);
        request.onsuccess = () => {
            const sessions = request.result;
            resolve(sessions);
        };
    });
}

function clearSyncedSessions(db, syncedIds) {
    return new Promise((resolve, reject) => {
        const transaction = db.transaction(['pendingSessions'], 'readwrite');
        const store = transaction.objectStore('pendingSessions');
        
        syncedIds.forEach(id => {
            store.delete(id);
        });
        
        transaction.onerror = () => reject(transaction.error);
        transaction.oncomplete = () => {
            console.log(`Cleared ${syncedIds.length} synced sessions`);
            resolve();
        };
    });
}
