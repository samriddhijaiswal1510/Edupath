const CACHE_NAME = 'edu-path-v2';
const STATIC_ASSETS = [
    '/',
    '/login',
    '/quiz',
    '/progress',
    '/static/style.css',
    '/static/manifest.json',
    'https://fonts.googleapis.com/css2?family=Inter:wght@100;300;400;500;600;700;800;900&display=swap',
    'https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:wght,FILL@100..700,0..1&display=swap'
];

const CDN_ASSETS = [
    'https://cdn.tailwindcss.com'
];

// Install event - cache static assets
self.addEventListener('install', (event) => {
    event.waitUntil(
        caches.open(CACHE_NAME)
            .then((cache) => {
                console.log('[SW] Cache opened');
                return cache.addAll(STATIC_ASSETS);
            })
            .catch((err) => {
                console.log('[SW] Cache failed:', err);
            })
    );
    self.skipWaiting();
});

// Activate event - clean up old caches
self.addEventListener('activate', (event) => {
    const cacheWhitelist = [CACHE_NAME];

    event.waitUntil(
        caches.keys().then((cacheNames) => {
            return Promise.all(
                cacheNames.map((cacheName) => {
                    if (cacheWhitelist.indexOf(cacheName) === -1) {
                        console.log('[SW] Deleting old cache:', cacheName);
                        return caches.delete(cacheName);
                    }
                })
            );
        })
    );
    self.clients.claim();
});

// Fetch event - serve from cache when offline
self.addEventListener('fetch', (event) => {
    const { request } = event;
    const url = new URL(request.url);

    // Skip non-GET requests
    if (request.method !== 'GET') {
        return;
    }

    // Skip tracking/analytics requests
    if (url.pathname.includes('analytics') ||
        url.pathname.includes('track') ||
        url.hostname.includes('google-analytics')) {
        return;
    }

    event.respondWith(
        caches.match(request)
            .then((response) => {
                // Return cached version if available
                if (response) {
                    return response;
                }

                // Clone the request for fetch
                const fetchRequest = request.clone();

                return fetch(fetchRequest)
                    .then((networkResponse) => {
                        // Don't cache invalid responses
                        if (!networkResponse || networkResponse.status !== 200 || networkResponse.type === 'error') {
                            return networkResponse;
                        }

                        // Clone response for cache
                        const responseToCache = networkResponse.clone();

                        // Cache valid responses
                        if (networkResponse.type === 'basic' || networkResponse.type === 'cors') {
                            caches.open(CACHE_NAME)
                                .then((cache) => {
                                    cache.put(request, responseToCache);
                                });
                        }

                        return networkResponse;
                    })
                    .catch(() => {
                        // Network failed - try to serve offline fallback
                        console.log('[SW] Network failed, serving offline content');

                        // For HTML pages, return the cached homepage
                        if (request.headers.get('accept').includes('text/html')) {
                            return caches.match('/');
                        }

                        // For other resources, return nothing
                        return new Response('', {
                            status: 503,
                            statusText: 'Service Unavailable'
                        });
                    });
            })
    );
});

// Handle background sync for offline form submissions
self.addEventListener('sync', (event) => {
    if (event.tag === 'sync-quiz-results') {
        event.waitUntil(syncQuizResults());
    }
});

async function syncQuizResults() {
    // Implementation for syncing quiz results when back online
    console.log('[SW] Syncing quiz results...');
}

// Handle push notifications (for future implementation)
self.addEventListener('push', (event) => {
    const data = event.data.json();
    const options = {
        body: data.body,
        icon: '/static/icon-192.png',
        badge: '/static/icon-192.png',
        vibrate: [100, 50, 100],
        data: {
            url: data.url
        }
    };

    event.waitUntil(
        self.registration.showNotification(data.title, options)
    );
});

// Handle notification clicks
self.addEventListener('notificationclick', (event) => {
    event.notification.close();
    event.waitUntil(
        clients.openWindow(event.notification.data.url)
    );
});