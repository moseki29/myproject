# Offline Support Implementation - Complete Testing Plan

## Pre-Testing Checklist

- [ ] All files created and modified per requirements
- [ ] Python syntax validated (run: `python validate_offline_syntax.py`)
- [ ] JavaScript syntax verified
- [ ] Flask dependencies installed (`pip install -r requirements.txt`)
- [ ] No database conflicts (fresh database on startup)
- [ ] Browser DevTools available (Chrome/Firefox/Safari/Edge)

## Test Environment Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Initialize Database
```bash
# Delete old database if exists
rm study_assistant.db

# Start app (will auto-create database)
python app.py
```

### 3. Access App
Open: http://localhost:5000

### 4. Create Test Account
- Go to Sign Up
- Create account: test@example.com / password123
- Note: Student type affects study methods shown

### 5. Add Test Module
- Go to Setup Modules
- Add module: "CS101 - Programming Fundamentals"
- Set difficulty: 4/5
- Set challenge: 3/5
- Keep other fields default

## Test Scenarios

### Scenario 1: Verify Service Worker Registration
**Objective:** Confirm Service Worker is registered and active

**Steps:**
1. Open app in browser
2. Open DevTools (F12)
3. Go to Application → Service Workers
4. Check box next to `/static/service_worker.js`

**Expected Results:**
- ✅ Service Worker shows as "active" and "running"
- ✅ No errors in console
- ✅ Offline indicator appears in header (showing "Online")

**Console Commands:**
```javascript
// Verify Service Worker
navigator.serviceWorker.controller

// List all registrations
navigator.serviceWorker.getRegistrations()
```

---

### Scenario 2: Verify Offline Indicator
**Objective:** Confirm offline/online indicator displays correctly

**Steps:**
1. Open app normally (should show "Online")
2. Look at top-right corner of header
3. Note the indicator color and text

**Expected Results:**
- ✅ Green indicator with "🟢 Online"
- ✅ Pulsing green dot animation
- ✅ Indicator positioned top-right (or top-center on mobile)

**CSS Verification:**
```javascript
// In DevTools Console:
const indicator = document.getElementById('offline-indicator');
console.log(indicator.className);  // Should include "online"
console.log(indicator.textContent); // Should show "Online"
```

---

### Scenario 3: Log Session While Online
**Objective:** Verify normal online operation still works

**Steps:**
1. Go to Dashboard
2. Fill form:
   - Module: CS101 - Programming Fundamentals
   - Date: Today
   - Duration: 60 minutes
   - Method: Active Recall
   - Effectiveness: 4 - Very effective
   - Topics: Chapter 1, Basics
   - Notes: Test session
3. Click "Log Study Session"

**Expected Results:**
- ✅ Success notification: "Study session logged! Great work! 🎉"
- ✅ Form resets
- ✅ "Total Sessions" count increases
- ✅ "Hours Studied" updates
- ✅ No errors in console

**Verification:**
```javascript
// Check if session was stored
fetch('/study-sessions').then(r => r.json()).then(console.log)
```

---

### Scenario 4: Enable Offline Mode
**Objective:** Simulate network disconnection

**Steps:**
1. Open DevTools (F12)
2. Go to Application → Service Workers
3. **Check the "Offline" checkbox**
4. Offline indicator should change immediately

**Expected Results:**
- ✅ Offline indicator turns RED
- ✅ Text shows "🔴 Offline"
- ✅ Pulsing animation changes to red
- ✅ App remains responsive

**Console Verification:**
```javascript
// Check connection status
navigator.onLine  // Should be false
window.offlineManager.isOnline  // Should be false

// Should also see console message:
// "App is now OFFLINE"
```

---

### Scenario 5: Log Session While Offline
**Objective:** Verify session queuing in IndexedDB

**Steps:**
1. Confirm offline mode is enabled (Offline checkbox checked)
2. Go to Dashboard
3. Fill form:
   - Module: CS101
   - Date: Today
   - Duration: 45
   - Method: Practice Questions
   - Effectiveness: 5
   - Topics: Debugging
   - Notes: Offline session
4. Click "Log Study Session"

**Expected Results:**
- ✅ Notification: "📝 Session saved offline. Will sync when online."
- ✅ Form resets
- ✅ Analytics do NOT update (session not in database yet)
- ✅ No errors in console

**Verification in IndexedDB:**
1. DevTools → Application → IndexedDB
2. Click "StudyAssistantDB"
3. Click "pendingSessions"
4. Should see session with:
   - `synced: false`
   - Your session data
   - Timestamp of when queued

---

### Scenario 6: Log Multiple Offline Sessions
**Objective:** Verify batch queuing works

**Steps:**
1. Confirm offline (checkbox still checked)
2. Log 3 more study sessions:
   - Session 2: 90 mins, Revision, effectiveness 3, Topics: "Functions"
   - Session 3: 120 mins, Spaced Repetition, effectiveness 4, Topics: "OOP"
   - Session 4: 60 mins, Note-taking, effectiveness 2, Topics: "Syntax"
3. All should show "saved offline" notification

**Expected Results:**
- ✅ All 4 sessions queued (see in IndexedDB)
- ✅ All marked `synced: false`
- ✅ All have timestamps
- ✅ Each has unique `id`

**IndexedDB Count:**
```javascript
// In DevTools Console:
const db = await window.offlineManager.db;
const tx = db.transaction('pendingSessions');
const store = tx.objectStore('pendingSessions');
store.getAll().onsuccess = (e) => {
  console.log(`${e.target.result.length} pending sessions`);
}
```

---

### Scenario 7: Go Back Online
**Objective:** Verify automatic sync triggers

**Steps:**
1. **Uncheck the "Offline" checkbox** in DevTools
2. Offline indicator should change to green immediately
3. Watch for sync status display
4. Check console for sync messages

**Expected Results:**
- ✅ Offline indicator: RED → GREEN
- ✅ Text changes: "🔴 Offline" → "🟢 Online"
- ✅ Notification: "🟢 Connection restored! Syncing data..."
- ✅ Sync status shows: "⏳ Syncing 4 sessions..."
- ✅ After 2-5 seconds: "✅ Synced 4 study sessions!"

**Console Output (Expected):**
```
App is now ONLINE
>>> SYNC STARTED
Syncing 4 pending sessions
Response status: 200
Marked 4 sessions as synced
<<< SYNC COMPLETED
```

---

### Scenario 8: Verify Synced Sessions in Database
**Objective:** Confirm sessions are now in server database

**Steps:**
1. Check browser IndexedDB:
   - Sessions should show `synced: true`
2. Dashboard should update:
   - Sessions count increases
   - Hours studied increases
   - Effectiveness averages update
3. Check server database (optional):

**Expected Results:**
- ✅ IndexedDB sessions marked `synced: true`
- ✅ Dashboard statistics updated:
   - Total Sessions: 4
   - Hours Studied: shows sum (4.5 hours from 270 mins)
   - Avg Effectiveness: calculated from all sessions
- ✅ No pending sessions in IndexedDB
- ✅ No errors in console

**Verification:**
```javascript
// Check analytics updated
fetch('/api/analytics').then(r => r.json()).then(data => {
  console.log(`Sessions: ${data.total_sessions}`);
  console.log(`Hours: ${data.total_hours}`);
  console.log(`Avg Effectiveness: ${data.avg_effectiveness}`);
})
```

---

### Scenario 9: Manual Sync Test
**Objective:** Verify manual sync via console

**Steps:**
1. Go offline again (check Offline box)
2. Log another session (Session 5)
3. Verify in IndexedDB (pending count: 1)
4. Go online (uncheck Offline)
5. Wait for auto-sync or manually trigger:

```javascript
// In DevTools Console, manually sync:
window.offlineManager.manualSync()
```

**Expected Results:**
- ✅ Auto-sync triggers automatically after going online
- ✅ Manual sync also works if called
- ✅ Session 5 synced and marked as `synced: true`
- ✅ Dashboard updated

---

### Scenario 10: Cache Verification
**Objective:** Verify Service Worker caching

**Steps:**
1. DevTools → Application → Cache Storage
2. Look for caches:
   - `study-assistant-v2` (static assets)
   - `study-assistant-api-v1` (API responses)
3. Click each cache to see contents

**Expected Results:**
- ✅ study-assistant-v2 contains:
  - `/` (home)
  - `/dashboard`
  - `/static/offline_manager.js`
  - `/static/service_worker.js`
  - CSS and HTML files
- ✅ study-assistant-api-v1 contains:
  - `/study-sessions` responses
  - `/api/analytics` responses

**Cache Size:** Should grow as resources are cached

---

### Scenario 11: Network Throttling Test
**Objective:** Test behavior on slow connection

**Steps:**
1. DevTools → Network → Throttling
2. Select "Slow 3G"
3. Refresh page
4. Log a session online

**Expected Results:**
- ✅ Page loads slower but completely
- ✅ Cached assets load faster
- ✅ Session logs successfully (slower)
- ✅ Service Worker handles slow connection gracefully

---

### Scenario 12: Mobile Responsive Test
**Objective:** Verify UI works on mobile

**Steps:**
1. DevTools → Toggle device toolbar (Ctrl+Shift+M)
2. Select iPhone 12 Pro
3. Log in and navigate dashboard
4. Check offline indicator position
5. Log a session offline and online

**Expected Results:**
- ✅ Offline indicator appears (repositioned for mobile)
- ✅ Sync status displays correctly
- ✅ Form remains usable
- ✅ Notifications appear properly
- ✅ No horizontal scroll needed

**Responsive Breakpoints Tested:**
- ✅ Mobile (375px - iPhone)
- ✅ Tablet (768px - iPad)
- ✅ Desktop (1200px+)

---

### Scenario 13: Browser Restart Test
**Objective:** Verify data persists across restarts

**Steps:**
1. Go offline
2. Log a session (Session 6)
3. **Fully close the browser**
4. Reopen and return to app
5. Check IndexedDB

**Expected Results:**
- ✅ Session 6 still in IndexedDB (persisted)
- ✅ Still marked `synced: false` (waiting to sync)
- ✅ Go online
- ✅ Auto-sync triggers
- ✅ Session 6 synced successfully

---

### Scenario 14: Error Handling Test
**Objective:** Verify graceful error handling

**Steps:**
1. Go offline
2. Log 2 sessions
3. Go online but simulate server error:
   - DevTools → Network → Block `/sync-sessions`
4. Try manual sync:

```javascript
window.offlineManager.manualSync()
```

**Expected Results:**
- ✅ Error notification appears
- ✅ Sessions remain in IndexedDB (not marked synced)
- ✅ Retry possible on next attempt
- ✅ No console crashes or errors
- ✅ App remains usable

---

### Scenario 15: Different Modules Test
**Objective:** Verify sync works with multiple modules

**Steps:**
1. Add another module: "MATH201 - Calculus"
2. Go offline
3. Log sessions for both modules:
   - CS101: 60 mins
   - MATH201: 90 mins
4. Go online
5. Verify both synced

**Expected Results:**
- ✅ Both sessions queued separately
- ✅ Both synced in batch
- ✅ Analytics show combined stats
- ✅ No module data loss

---

## Comprehensive Checklist

### Service Worker Tests
- [ ] Service Worker registers successfully
- [ ] Service Worker appears as "active, running"
- [ ] Fetch events logged in console
- [ ] Cache created and populated
- [ ] Offline mode works via DevTools

### Offline Manager Tests
- [ ] OfflineManager initializes on page load
- [ ] IndexedDB creates successfully
- [ ] Online/offline detection works
- [ ] Notifications display correctly
- [ ] Pending count updates

### Session Logging Tests
- [ ] Online session logging works (immediate)
- [ ] Offline session logging queues locally
- [ ] Session data validated before queueing
- [ ] Notifications differentiate online/offline
- [ ] Form resets properly after submission

### Sync Tests
- [ ] Auto-sync triggers when online
- [ ] Manual sync via console works
- [ ] Batch sync of multiple sessions
- [ ] Synced sessions marked in IndexedDB
- [ ] Sessions removed from pending after sync
- [ ] Partial sync handled (some fail, some succeed)

### UI Tests
- [ ] Offline indicator appears and updates
- [ ] Sync status display shows and hides
- [ ] Animations smooth and visible
- [ ] Mobile layout responsive
- [ ] All buttons clickable
- [ ] Notifications readable

### Analytics Tests
- [ ] Dashboard updates after sync
- [ ] Total sessions count correct
- [ ] Hours studied calculated correctly
- [ ] Streak tracking works
- [ ] Effectiveness average accurate

### Data Persistence Tests
- [ ] Data persists across page reloads
- [ ] Data persists across browser restart
- [ ] No data loss on connection changes
- [ ] No duplicate sessions on retry

### Error Handling Tests
- [ ] Network timeout handled gracefully
- [ ] Invalid data rejected
- [ ] Server errors show notifications
- [ ] Partial failures don't crash app
- [ ] Retry logic works

### Performance Tests
- [ ] Page loads within 3 seconds
- [ ] Session logging takes < 1 second
- [ ] Sync completes in 2-5 seconds (5 sessions)
- [ ] No memory leaks on page reload
- [ ] Cache reduces page load time

### Security Tests
- [ ] Sessions require authentication
- [ ] User can only see own sessions
- [ ] XSS prevention (no inline scripts execute)
- [ ] CSRF tokens if applicable
- [ ] No sensitive data in localStorage

### Compatibility Tests
- [ ] Chrome (latest)
- [ ] Firefox (latest)
- [ ] Safari (latest)
- [ ] Edge (latest)
- [ ] Mobile Chrome
- [ ] Mobile Safari

## Troubleshooting During Testing

### Service Worker Not Showing
```javascript
// Check registration
navigator.serviceWorker.getRegistrations().then(console.log)

// Unregister if needed:
navigator.serviceWorker.getRegistrations().then(regs =>
  Promise.all(regs.map(r => r.unregister()))
).then(() => location.reload())
```

### IndexedDB Not Creating
```javascript
// Check IndexedDB
window.indexedDB

// Clear database:
indexedDB.deleteDatabase('StudyAssistantDB')
// Then refresh page
```

### Sessions Not Syncing
```javascript
// Check pending count
window.offlineManager.pendingSessionsCount

// Get all pending:
window.offlineManager.getPendingSessionsForUI().then(console.log)

// Try manual sync:
window.offlineManager.manualSync()
```

### Offline Indicator Not Showing
```javascript
// Check if initialized
window.offlineManager

// Check DOM element
document.getElementById('offline-indicator')

// Verify CSS
getComputedStyle(document.getElementById('offline-indicator'))
```

## Test Report Template

```
Test Date: [DATE]
Browser: [BROWSER & VERSION]
OS: [OPERATING SYSTEM]

Tests Run: [X] / [TOTAL]
Tests Passed: [X]
Tests Failed: [X]

Failed Tests:
- [Issue description]
- [Steps to reproduce]
- [Expected vs Actual result]

Notes:
- [Any observations]
- [Performance metrics]
- [Browser-specific issues]

Overall Status: [PASS/FAIL]
```

---

**Test Duration:** Approximately 2-3 hours for comprehensive testing
**Recommended Testing:** All scenarios should be tested
**Critical Scenarios:** 4, 5, 7, 8 must pass
**Full Sign-Off:** After successful completion of all tests
