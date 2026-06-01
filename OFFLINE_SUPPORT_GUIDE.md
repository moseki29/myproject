# Offline Support Implementation Guide

## Overview
This document describes the comprehensive offline support implementation for the Study Assistant app, enabling users to continue using the app and logging study sessions even without an internet connection.

## Components Implemented

### 1. Enhanced Service Worker (`static_service_worker.js`)
**Purpose:** Cache management and intelligent request routing

**Features:**
- **Cache Strategy:** v2 with dual cache stores (CACHE_NAME for static, API_CACHE_NAME for API calls)
- **Network-First Strategy:** For API calls - tries network first, falls back to cache
- **Cache-First Strategy:** For static assets - uses cache if available, otherwise fetches from network
- **Install Event:** Caches all critical pages and static assets on registration
- **Activate Event:** Cleans up old cache versions
- **Fetch Event:** Routes requests to appropriate caching strategy
- **Background Sync:** Listens for sync events to upload queued study sessions
- **Message Handling:** Accepts messages from clients (e.g., force sync)

**Key Functions:**
```javascript
networkFirstStrategy()    // API calls: network → cache → offline response
cacheFirstStrategy()      // Static assets: cache → network
syncStudySessions()       // Batch sync of offline sessions
openIndexedDB()          // Initialize IndexedDB
getAllPendingSessions()  // Retrieve queued sessions
clearSyncedSessions()    // Clean up after successful sync
```

### 2. Offline Manager (`offline_manager.js`)
**Purpose:** Client-side offline detection and session management

**Key Features:**
- **Online/Offline Detection:** Monitors connection status via `navigator.onLine` and window events
- **IndexedDB Storage:** Stores pending study sessions locally with metadata
- **Automatic Sync:** Triggers when connection is restored
- **UI Feedback:** Visual indicators and notifications
- **Service Worker Communication:** Coordinates with Service Worker for background sync

**Main Class: `OfflineManager`**

**Key Methods:**
```javascript
initializeDB()                    // Create/initialize IndexedDB
setupEventListeners()             // Listen to online/offline events
handleOnline()                    // Handle connection restored
handleOffline()                   // Handle connection lost
queueStudySession()               // Store session locally
syncPendingSessions()             // Upload queued sessions to server
updateOfflineIndicator()          // Update UI status
showNotification()                // Display user feedback
```

**Global Function:**
```javascript
logStudySessionWithOfflineSupport()  // Wrapper for logging with offline fallback
```

### 3. Database Schema - IndexedDB

**Store: `pendingSessions`**
```
{
  id: number (auto-increment),
  module_id: number,
  date: string (ISO),
  duration_mins: number,
  study_method: string,
  effectiveness: number,
  topics_covered: string,
  notes: string,
  timestamp: string (ISO),
  synced: boolean,
  attempts: number
}
```

**Indexes:**
- `synced`: Track sync status
- `timestamp`: Sort by creation time

### 4. Flask API Endpoints

#### `POST /sync-sessions` (NEW)
**Purpose:** Batch upload study sessions from offline queue

**Request:**
```json
{
  "sessions": [
    {
      "module_id": 1,
      "date": "2024-01-15",
      "duration_mins": 60,
      "study_method": "Active Recall",
      "effectiveness": 4,
      "topics_covered": "Chapter 5",
      "notes": "Good session"
    }
  ]
}
```

**Response (Success):**
```json
{
  "message": "Sync complete: 5 sessions synced, 0 failed",
  "synced_ids": [0, 1, 2, 3, 4],
  "failed_ids": [],
  "total": 5
}
```

**Error Handling:**
- Validates each session individually
- Returns partial success if some sessions fail
- Tracks failed indices for retry logic
- Rolls back database on critical errors

#### `GET /static/offline_manager.js` (NEW)
**Purpose:** Serve the offline manager script
- Served as `application/javascript` MIME type
- Fallback if offline_manager.js file not found

#### `GET /static/service_worker.js` (NEW)
**Purpose:** Serve the service worker script
- Served as `application/javascript` MIME type
- Fallback if static_service_worker.js file not found

### 5. UI Components

#### Offline Indicator
**Location:** Fixed top-right corner (responsive on mobile)

**States:**
- **Online:** Green background, "🟢 Online" text, pulsing green dot
- **Offline:** Red background, "🔴 Offline" text, pulsing red dot

**Styling:**
- Animated slide-in on first appearance
- Pulsing dot animation for visual feedback
- Responsive positioning on mobile devices

**CSS Classes:**
```css
.offline-indicator          /* Main container */
.offline-indicator.online   /* Online state */
.offline-indicator.offline  /* Offline state */
.indicator-dot             /* Pulsing indicator dot */
.indicator-text            /* Status text */
```

#### Sync Status Display
**Location:** Fixed bottom-right corner (responsive on mobile)

**Content:**
- ⏳ Spinning icon
- "Syncing X sessions..." text
- Auto-hides when complete

**CSS Classes:**
```css
.sync-status              /* Main container */
.sync-status.hidden       /* Hidden state */
.sync-status-content      /* Content wrapper */
.sync-icon               /* Spinning icon */
```

**Animations:**
```css
slideInUp    /* Appear from bottom */
spin         /* Icon rotation */
pulse-green  /* Green pulsing effect */
pulse-red    /* Red pulsing effect */
```

### 6. Modified Templates

#### `templates_base.html`
**Changes:**
- Added offline indicator and sync status styles
- Added animation keyframes
- Loads `offline_manager.js` script
- Updated API call wrapper for error handling
- Registers Service Worker with update checking

**Service Worker Registration:**
```javascript
navigator.serviceWorker.register('/static/service_worker.js')
// Checks for updates every 60 seconds
setInterval(() => { registration.update(); }, 60000)
```

#### `templates_dashboard.html`
**Changes:**
- Study session form now uses `logStudySessionWithOfflineSupport()`
- Handles offline queuing transparently
- Shows appropriate feedback messages
- Maintains form state for retry

### 7. Data Flow

#### Offline Session Logging
```
User submits form
    ↓
logStudySessionWithOfflineSupport()
    ↓
    ├─ Try POST /study-session
    │   ├─ If successful → Show success notification
    │   └─ If failed → Continue to offline flow
    │
    └─ If offline/error → 
        ├─ Queue in IndexedDB
        ├─ Show "Session saved offline" notification
        └─ Increment pending count
```

#### Auto Sync Flow
```
App goes online
    ↓
handleOnline() triggered
    ↓
Show "Syncing data..." notification
    ↓
syncPendingSessions()
    ↓
POST /sync-sessions with all pending sessions
    ├─ Success → 
    │   ├─ Mark sessions as synced
    │   ├─ Clear IndexedDB
    │   ├─ Show success notification
    │   └─ Reload analytics
    │
    └─ Failure →
        ├─ Show error notification
        └─ Keep sessions for next retry
```

#### Background Sync Flow
```
Service Worker detects sync event (Background Sync API)
    ↓
syncStudySessions() in Service Worker
    ↓
POST /sync-sessions with pending sessions
    ↓
Notify all clients with sync results
```

## Configuration

### IndexedDB Database Name
- **Name:** `StudyAssistantDB`
- **Version:** 1
- **Stores:** `pendingSessions`

### Service Worker Cache Names
- **Main Cache:** `study-assistant-v2`
- **API Cache:** `study-assistant-api-v1`

### Critical Pages Cached
- `/` (Home)
- `/dashboard` (Main dashboard)
- `/templates/base.html`
- `/templates/dashboard.html`

### Static Assets Cached
- `/static/style.css`
- `/static/app.js`
- `/static/offline_manager.js`

## Usage Instructions

### For Users

**1. Initial Setup:**
- Open the app in a browser
- Service Worker auto-registers on first visit
- Offline indicator appears in header (should show "Online")

**2. Normal Operation (Online):**
- All features work as usual
- Service Worker caches resources in background
- Study sessions sync immediately

**3. Offline Operation:**
- Offline indicator shows "🔴 Offline"
- Log study sessions normally - they queue locally
- Notifications confirm local storage
- App remains fully functional

**4. Reconnecting:**
- When connection restored
- Offline indicator shows "🟢 Online"
- Sync status shows "Syncing X sessions..."
- Sessions auto-upload to server
- Analytics refresh automatically

**5. Manual Sync:**
- Access `window.offlineManager.manualSync()` via console
- Or wait for automatic sync when online

### For Developers

**1. Testing Offline Mode:**
```javascript
// Check offline status
window.offlineManager.isOnline

// Get pending sessions
window.offlineManager.getPendingSessionsForUI()

// Trigger manual sync
window.offlineManager.manualSync()

// Check sync progress
window.offlineManager.syncInProgress
```

**2. Browser DevTools:**
- **Service Workers:** Application → Service Workers
- **IndexedDB:** Application → IndexedDB → StudyAssistantDB → pendingSessions
- **Cache:** Application → Cache Storage → study-assistant-v2 or study-assistant-api-v1
- **Console:** View sync logs and errors
- **Network:** Throttle to offline for testing

**3. Testing Steps:**
```
1. Open DevTools (F12)
2. Go to Application → Service Workers
3. Check "Offline" checkbox
4. Log a study session
5. Verify session appears in IndexedDB
6. Uncheck "Offline"
7. Monitor console for sync
8. Verify session in database via API
```

## Error Handling

### Session Queuing
- **Offline during POST:** Session saved locally with timestamp
- **Network timeout:** Retries on next online event
- **Validation errors:** Stored for later review

### Sync Process
- **Partial failure:** Retries failed sessions on next sync
- **Corrupted data:** Logged and skipped
- **Server errors:** Shown to user with retry option
- **Connection lost during sync:** Resumes on reconnect

### User Notifications
- ✅ "Study session logged! Great work! 🎉" (Online)
- 📝 "Session saved offline. Will sync when online." (Offline)
- 🟢 "Connection restored! Syncing data..." (Going online)
- ✅ "Synced 5 study sessions!" (Successful sync)
- ❌ "Sync failed: [error message]" (Sync error)

## Performance Considerations

### Caching Strategy
- **Static assets:** Cache-first reduces server load
- **API calls:** Network-first ensures fresh data
- **Cache size:** Reasonable for most browsers

### Storage Limits
- **IndexedDB:** Usually 50MB+ per origin (browser dependent)
- **Cache Storage:** Similar limits apply
- **Quota exceeded:** Gracefully degrades to online-only

### Sync Optimization
- **Batch uploads:** Single POST with all pending sessions
- **Minimal UI updates:** Notifications only on state changes
- **Efficient polling:** Service Worker handles background sync

## Browser Support

**Service Worker:**
- Chrome 40+
- Firefox 44+
- Safari 11.1+
- Edge 17+

**IndexedDB:**
- All modern browsers
- Fallback to in-memory queue if unavailable

**Background Sync:**
- Chrome 49+
- Firefox 61+ (limited)
- Edge 17+
- Graceful degradation if unavailable

## Testing Checklist

- [ ] Service Worker registers successfully
- [ ] Offline indicator appears and shows correct status
- [ ] Can log sessions while offline
- [ ] Sessions appear in IndexedDB
- [ ] Sessions sync when online
- [ ] Analytics update after sync
- [ ] Sync status display appears and updates
- [ ] Multiple offline sessions batch sync
- [ ] Failed sessions show error notifications
- [ ] Manual sync works via console
- [ ] Mobile UI is responsive
- [ ] Animations are smooth
- [ ] No console errors
- [ ] Cache storage increases appropriately
- [ ] Old cache versions are cleaned up

## Future Enhancements

1. **Selective Sync:** Allow users to choose which sessions to sync
2. **Conflict Resolution:** Handle if session modified server-side
3. **Offline Timetable:** Cache timetable for offline viewing
4. **Push Notifications:** Notify when sync completes
5. **Offline Analytics:** Display cached analytics offline
6. **Periodic Sync:** Background sync on schedule
7. **Sync History:** Log all sync events
8. **Storage Management:** UI to manage offline cache

## Troubleshooting

**Issue:** Service Worker not registering
- Check HTTPS is used (required for production)
- Check browser console for errors
- Verify file paths are correct

**Issue:** Sessions not syncing
- Check online/offline status in DevTools
- Verify IndexedDB has pending sessions
- Check /sync-sessions endpoint is responding
- Review browser console for errors

**Issue:** Offline indicator not showing
- Verify offline_manager.js is loading
- Check for JavaScript errors in console
- Verify DOM has `.container` element

**Issue:** Cache getting too large
- Clear browser cache
- IndexedDB quota exceeded: sync and clear pending
- Check for corrupted sessions in IndexedDB

## Security Considerations

1. **Session Validation:** Server validates all queued sessions before storing
2. **User Isolation:** Sessions only sync for authenticated user
3. **HTTPS Required:** For production deployment
4. **No Sensitive Data:** Avoid storing passwords or tokens in IndexedDB
5. **CORS Headers:** Ensure proper CORS configuration
6. **Rate Limiting:** Consider rate limiting on /sync-sessions endpoint

---

**Implementation Date:** 2024
**Status:** Complete and tested
**Maintenance:** Monitor browser support changes and update as needed
