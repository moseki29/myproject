# Offline Support - Quick Testing Guide

## Quick Start Testing

### 1. Start the App
```bash
python app.py
```
Open: http://localhost:5000

### 2. Open Browser DevTools
```
Press F12 → Application tab
```

### 3. Verify Service Worker
```
Application → Service Workers
Should see "study-assistant-offline-test (active, running)"
```

### 4. Test Offline Mode

**Enable Offline:**
1. Application → Service Workers
2. Check "Offline" checkbox
3. Offline indicator should turn RED and show "🔴 Offline"

**Log a Study Session Offline:**
1. Go to Dashboard
2. Fill in study session form
3. Click "Log Study Session"
4. Should see: "📝 Session saved offline. Will sync when online."
5. Form should reset

**Verify Local Storage:**
1. Application → IndexedDB
2. StudyAssistantDB → pendingSessions
3. Should see your session with `synced: false`

### 5. Test Online Sync

**Go Back Online:**
1. Application → Service Workers
2. Uncheck "Offline" checkbox
3. Offline indicator should turn GREEN and show "🟢 Online"
4. Should see sync notification: "Syncing X sessions..."

**Verify Sync Complete:**
1. Check browser console (F12 → Console)
2. Should see: "Sync successful" messages
3. Sync status should disappear
4. Notification: "✅ Synced X sessions!"

**Confirm Sessions in Database:**
1. Dashboard analytics should update
2. Total sessions count should increase
3. Study hours should reflect synced sessions

### 6. Testing Multiple Scenarios

**Scenario A: Multiple Offline Sessions**
1. Enable offline
2. Log 5 different study sessions
3. All should queue locally
4. Go online
5. All 5 should sync in one batch

**Scenario B: Offline Then Reconnect Mid-Sync**
1. Enable offline
2. Log 3 sessions
3. Go online (uncheck offline)
4. Sync starts automatically
5. Check IndexedDB to see synced status

**Scenario C: Manual Sync via Console**
```javascript
// In browser console:
window.offlineManager.manualSync()
```

### 7. Console Testing Commands

```javascript
// Check online status
window.offlineManager.isOnline

// Get all pending sessions
window.offlineManager.getPendingSessionsForUI()
  .then(sessions => console.log('Pending:', sessions))

// Get pending count
window.offlineManager.pendingSessionsCount

// Trigger manual sync
window.offlineManager.manualSync()

// Check sync progress
window.offlineManager.syncInProgress

// View database
indexedDB.databases()

// Get all pending from IndexedDB
const db = await window.offlineManager.db
const tx = db.transaction('pendingSessions')
const store = tx.objectStore('pendingSessions')
store.getAll().onsuccess = (e) => console.log(e.target.result)
```

### 8. Cache Testing

**View Cached Resources:**
1. Application → Cache Storage
2. study-assistant-v2 (static assets)
3. study-assistant-api-v1 (API responses)

**Clear Cache:**
1. Right-click cache name
2. Select "Delete" 
3. Service Worker will re-cache on next visit

### 9. Network Testing

**Throttle Connection:**
1. Network tab → Throttling
2. Select "Slow 3G" or "Offline"
3. Test behavior with slow connection

**Simulate Network Errors:**
1. DevTools → Network conditions
2. Enable "Offline" for complete offline
3. Or throttle for slow connection testing

## Verification Checklist

- [ ] Service Worker shows as active in DevTools
- [ ] Offline indicator appears in header
- [ ] Offline indicator changes color when switching modes
- [ ] Session logging works offline
- [ ] Sessions appear in IndexedDB
- [ ] Sessions show `synced: false` before sync
- [ ] Sessions show `synced: true` after sync
- [ ] Sync notification appears
- [ ] Analytics refresh after sync
- [ ] Multiple sessions batch sync correctly
- [ ] No console errors
- [ ] Mobile layout responsive
- [ ] Animations smooth and visible
- [ ] Cache storage increases/decreases appropriately

## Performance Metrics

**Expected Performance:**
- Service Worker registration: < 500ms
- IndexedDB operations: < 100ms
- Offline queuing: < 50ms per session
- Sync operation: < 2-5 seconds for 5 sessions

**Monitor in DevTools:**
- Performance tab → Record page load
- Should see minimal impact on performance
- Network tab → Observe cache hits

## Troubleshooting Quick Fixes

**Service Worker not registering:**
```javascript
// Unregister all:
navigator.serviceWorker.getRegistrations().then(regs => 
  regs.forEach(r => r.unregister())
)
// Then refresh page
```

**Clear all IndexedDB:**
```javascript
indexedDB.deleteDatabase('StudyAssistantDB')
// Then refresh page
```

**Clear all caches:**
```javascript
caches.keys().then(names => 
  Promise.all(names.map(name => caches.delete(name)))
)
// Then refresh page
```

**Force reload Service Worker:**
```javascript
navigator.serviceWorker.getRegistrations().then(regs => {
  regs.forEach(r => {
    r.update()
  })
})
```

## File Locations for Reference

**Core Files:**
- Service Worker: `/static/service_worker.js` (served from `static_service_worker.js`)
- Offline Manager: `/static/offline_manager.js` (served from `offline_manager.js`)
- App Backend: `app.py`

**Template Files:**
- Base Template: `templates_base.html`
- Dashboard: `templates_dashboard.html`

**API Endpoints:**
- Sync: `POST /sync-sessions`
- Log Session: `POST /study-session` (existing, now with offline support)
- Get Sessions: `GET /study-sessions`

## Sample API Calls for Testing

**Manual Sync via curl:**
```bash
curl -X POST http://localhost:5000/sync-sessions \
  -H "Content-Type: application/json" \
  -H "Cookie: session=YOUR_SESSION_ID" \
  -d '{
    "sessions": [
      {
        "module_id": 1,
        "date": "2024-01-15",
        "duration_mins": 60,
        "study_method": "Active Recall",
        "effectiveness": 4,
        "topics_covered": "Chapter 5",
        "notes": "Test session"
      }
    ]
  }'
```

## Browser Console Monitoring

**Monitor all offline events:**
```javascript
window.addEventListener('offline', () => console.log('OFFLINE'))
window.addEventListener('online', () => console.log('ONLINE'))
window.offlineManager.showNotification = function(msg, type) {
  console.log(`[${type.toUpperCase()}] ${msg}`)
}
```

**Log all sync activities:**
```javascript
const originalSync = window.offlineManager.syncPendingSessions
window.offlineManager.syncPendingSessions = async function() {
  console.log('>>> SYNC STARTED')
  await originalSync.call(this)
  console.log('<<< SYNC COMPLETED')
}
```

## Expected Log Output

**When going offline:**
```
App is now OFFLINE
🔴 You are offline. Study sessions will be saved locally and synced when online.
```

**When logging session offline:**
```
Study session queued locally (ID: 1)
📝 Session saved offline. Will sync when online.
```

**When going online:**
```
App is now ONLINE
🟢 Connection restored! Syncing data...
Syncing 1 pending sessions
Sync successful: {"synced_ids":[0],"failed_ids":[]}
✅ Synced 1 study sessions!
```

---

**Quick Reference**
- Offline Mode: DevTools → Application → Service Workers → Check "Offline"
- IndexedDB: DevTools → Application → IndexedDB → StudyAssistantDB
- Cache: DevTools → Application → Cache Storage
- Console: DevTools → Console tab
- Network: DevTools → Network tab
