# Offline Support - API Reference

## Endpoints

### POST /study-session
**Purpose:** Log a single study session (works online and offline)

**Authentication:** Required (login_required)

**Request Body:**
```json
{
  "module_id": 1,
  "date": "2024-01-15",
  "duration_mins": 60,
  "study_method": "Active Recall",
  "effectiveness": 4,
  "topics_covered": "Chapter 5, Quadratic equations",
  "notes": "Great session, concepts clear"
}
```

**Response (Online Success - 201):**
```json
{
  "message": "Study session logged",
  "session": {
    "id": 42,
    "user_id": 1,
    "module_id": 1,
    "date": "2024-01-15",
    "duration_mins": 60,
    "study_method": "Active Recall",
    "effectiveness": 4,
    "topics_covered": "Chapter 5, Quadratic equations",
    "notes": "Great session, concepts clear",
    "created_at": "2024-01-15T10:30:45.123456"
  }
}
```

**Offline Handling:**
- If offline, returned as `{"offline": true, "message": "Session queued offline"}`
- Session stored in IndexedDB with timestamp
- Will sync when online


### POST /sync-sessions (NEW)
**Purpose:** Batch upload multiple study sessions from offline queue

**Authentication:** Required (login_required)

**Request Body:**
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
      "notes": "Session 1"
    },
    {
      "module_id": 2,
      "date": "2024-01-16",
      "duration_mins": 90,
      "study_method": "Practice Questions",
      "effectiveness": 5,
      "topics_covered": "Calculus",
      "notes": "Session 2"
    }
  ]
}
```

**Response (Success - 200):**
```json
{
  "message": "Sync complete: 2 sessions synced, 0 failed",
  "synced_ids": [0, 1],
  "failed_ids": [],
  "total": 2
}
```

**Response (Partial Success - 200):**
```json
{
  "message": "Sync complete: 1 sessions synced, 1 failed",
  "synced_ids": [0],
  "failed_ids": [1],
  "total": 2
}
```

**Error Response (500):**
```json
{
  "error": "Sync failed: database error"
}
```

**Client-Side Handling:**
- Each request element has an index (0, 1, 2, ...)
- synced_ids contains indices of successfully stored sessions
- failed_ids contains indices of failed sessions
- Failed sessions remain in IndexedDB for retry
- Successful sessions are marked as synced


### GET /study-sessions
**Purpose:** Get all study sessions for current user

**Authentication:** Required

**Query Parameters:**
- `module_id` (optional): Filter by module
- `days` (optional): Get last N days (default: 30)

**Response:**
```json
[
  {
    "id": 42,
    "user_id": 1,
    "module_id": 1,
    "date": "2024-01-15",
    "duration_mins": 60,
    "study_method": "Active Recall",
    "effectiveness": 4,
    "topics_covered": "Chapter 5",
    "notes": "Great session",
    "created_at": "2024-01-15T10:30:45.123456"
  }
]
```

## Service Scripts

### GET /static/offline_manager.js
**Purpose:** Serve the offline manager script

**Content-Type:** application/javascript

**Size:** ~14KB

**Includes:**
- OfflineManager class
- IndexedDB management
- Online/offline detection
- Sync functionality
- UI helpers

### GET /static/service_worker.js
**Purpose:** Serve the enhanced service worker

**Content-Type:** application/javascript

**Size:** ~8KB

**Includes:**
- Cache strategies
- Fetch event handling
- Background sync
- Service Worker lifecycle


## Data Models

### Study Session (Database)
```python
class StudySession:
    id: int                 # Primary key
    user_id: int           # Foreign key to User
    module_id: int         # Foreign key to Module
    date: date             # Study date
    duration_mins: int     # Duration in minutes
    study_method: str      # Study technique used
    effectiveness: int     # 1-5 effectiveness rating
    notes: str             # Optional notes
    topics_covered: str    # Topics studied
    created_at: datetime   # Timestamp
```

### Offline Session (IndexedDB)
```javascript
{
  id: number,             // Auto-increment primary key
  module_id: number,
  date: string,           // ISO 8601 date
  duration_mins: number,
  study_method: string,
  effectiveness: number,
  topics_covered: string,
  notes: string,
  timestamp: string,      // ISO 8601 when queued
  synced: boolean,        // Sync status
  attempts: number        // Sync attempts
}
```

### Sync Request
```json
{
  "sessions": [
    {
      "module_id": number,
      "date": "YYYY-MM-DD",
      "duration_mins": number,
      "study_method": string,
      "effectiveness": number,
      "topics_covered": string,
      "notes": string
    }
  ]
}
```

### Sync Response
```json
{
  "message": "string",
  "synced_ids": [number],  // Indices of successful sessions
  "failed_ids": [number],  // Indices of failed sessions
  "total": number          // Total sessions sent
}
```


## Error Codes & Responses

### 400 Bad Request
```json
{
  "error": "Invalid request format"
}
```

### 401 Unauthorized
```json
{
  "error": "Authentication required"
}
```

### 404 Not Found
```json
{
  "error": "Resource not found"
}
```

### 500 Server Error
```json
{
  "error": "Server error message"
}
```

### 503 Service Unavailable (Offline Fallback)
```
Offline - Resource not available
```


## Request Examples

### cURL - Log Single Session
```bash
curl -X POST http://localhost:5000/study-session \
  -H "Content-Type: application/json" \
  -H "Cookie: session=your_session_id" \
  -d '{
    "module_id": 1,
    "date": "2024-01-15",
    "duration_mins": 60,
    "study_method": "Active Recall",
    "effectiveness": 4,
    "topics_covered": "Chapter 5",
    "notes": "Great session"
  }'
```

### cURL - Batch Sync Sessions
```bash
curl -X POST http://localhost:5000/sync-sessions \
  -H "Content-Type: application/json" \
  -H "Cookie: session=your_session_id" \
  -d '{
    "sessions": [
      {
        "module_id": 1,
        "date": "2024-01-15",
        "duration_mins": 60,
        "study_method": "Active Recall",
        "effectiveness": 4,
        "topics_covered": "Chapter 5",
        "notes": "Session 1"
      },
      {
        "module_id": 2,
        "date": "2024-01-16",
        "duration_mins": 90,
        "study_method": "Practice Questions",
        "effectiveness": 5,
        "topics_covered": "Calculus",
        "notes": "Session 2"
      }
    ]
  }'
```

### JavaScript - Log with Offline Support
```javascript
// Automatically handles offline:
const result = await logStudySessionWithOfflineSupport({
  module_id: 1,
  date: "2024-01-15",
  duration_mins: 60,
  study_method: "Active Recall",
  effectiveness: 4,
  topics_covered: "Chapter 5",
  notes: "Great session"
});

if (result.offline) {
  console.log("Session saved offline");
} else {
  console.log("Session synced:", result.session);
}
```

### JavaScript - Manual Sync
```javascript
// Trigger manual sync
await window.offlineManager.syncPendingSessions();

// Get pending count
const count = window.offlineManager.pendingSessionsCount;
console.log(`${count} sessions pending sync`);

// Get pending sessions
const pending = await window.offlineManager.getPendingSessionsForUI();
console.log(pending);
```


## Status Codes

| Code | Meaning | Scenario |
|------|---------|----------|
| 200 | OK | Sync successful (partial or full) |
| 201 | Created | Session logged successfully |
| 204 | No Content | Successful deletion |
| 400 | Bad Request | Invalid request format |
| 401 | Unauthorized | Not authenticated |
| 404 | Not Found | Resource doesn't exist |
| 500 | Server Error | Database or server error |
| 503 | Unavailable | Offline (Service Worker fallback) |


## Validation Rules

### Study Session Validation
- `module_id`: Required, must exist in database
- `date`: Required, valid ISO 8601 date
- `duration_mins`: Required, integer 1-480
- `study_method`: Required, non-empty string
- `effectiveness`: Required, integer 1-5
- `topics_covered`: Optional, string
- `notes`: Optional, string

### Sync Request Validation
- `sessions`: Required, array of objects
- Each session must pass Study Session validation
- Maximum 100 sessions per request recommended
- Empty sessions array returns success (0 synced)


## Rate Limiting Recommendations

For production deployment:
- `/study-session`: 100 requests per hour per user
- `/sync-sessions`: 50 requests per hour per user
- `/study-sessions`: 200 requests per hour per user
- `/static/*`: No limit (cached)


## CORS Headers

For cross-origin requests:
```
Access-Control-Allow-Origin: https://your-domain.com
Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS
Access-Control-Allow-Headers: Content-Type, Authorization
Access-Control-Allow-Credentials: true
Access-Control-Max-Age: 3600
```


## Performance Metrics

### Expected Response Times
- POST /study-session: ~100-200ms (online), <50ms (cached)
- POST /sync-sessions: ~500ms - 2s (depending on session count)
- GET /study-sessions: ~200-300ms (online), <100ms (cached)
- GET /static/offline_manager.js: <50ms (cached)


## Authentication Flow

All endpoints require:
1. Session cookie with `user_id`
2. Validated via `@login_required` decorator
3. Sessions remain valid across offline operations
4. New authentication after 24 hours (configurable)

---

**Last Updated:** 2024
**API Version:** 1.0
**Status:** Stable
