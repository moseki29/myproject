# Timetable API Endpoints Documentation

## Base URL
```
http://localhost:5000
```

## Authentication
All endpoints require user to be logged in (session['user_id'] must be set).

---

## Endpoints

### 1. GET /timetable
**Description**: Retrieve user's current timetable grouped by day of week

**Request**:
```bash
curl -X GET http://localhost:5000/timetable \
  -H "Cookie: session=<session_cookie>"
```

**Response** (200 OK):
```json
{
  "Monday": [
    {
      "id": 1,
      "module_id": 1,
      "module_name": "Mathematics",
      "day_of_week": 0,
      "day_name": "Monday",
      "start_time": "09:00",
      "end_time": "11:00",
      "study_method": "Revision",
      "priority": 10,
      "created_at": "2024-01-15T10:30:00"
    }
  ],
  "Tuesday": [],
  ...
}
```

**Error Response** (401 Unauthorized):
```json
{
  "error": "Not found"
}
```

---

### 2. POST /generate-timetable
**Description**: Auto-generate personalized timetable based on user's modules

**Request**:
```bash
curl -X POST http://localhost:5000/generate-timetable \
  -H "Cookie: session=<session_cookie>" \
  -H "Content-Type: application/json" \
  -d '{}'
```

**Response** (201 Created):
```json
{
  "message": "Timetable generated successfully",
  "timetable": [
    {
      "id": 1,
      "module_id": 1,
      "module_name": "Mathematics",
      "day_of_week": 0,
      "day_name": "Monday",
      "start_time": "09:00",
      "end_time": "11:00",
      "study_method": "Revision",
      "priority": 10,
      "created_at": "2024-01-15T10:30:00"
    },
    ...
  ]
}
```

**Error Response** (400 Bad Request):
```json
{
  "error": "No modules found"
}
```

**Error Response** (500 Internal Server Error):
```json
{
  "error": "Error message"
}
```

---

### 3. PUT /timetable/<id>
**Description**: Update a specific timetable entry

**Request**:
```bash
curl -X PUT http://localhost:5000/timetable/1 \
  -H "Cookie: session=<session_cookie>" \
  -H "Content-Type: application/json" \
  -d '{
    "day_of_week": 0,
    "start_time": "10:00",
    "end_time": "12:00",
    "study_method": "Active Recall",
    "priority": 8
  }'
```

**Request Parameters**:
- `day_of_week` (optional, int): 0-6 (Monday-Sunday)
- `start_time` (optional, string): HH:MM format
- `end_time` (optional, string): HH:MM format
- `study_method` (optional, string): Study method name
- `priority` (optional, int): Priority score

**Response** (200 OK):
```json
{
  "message": "Timetable entry updated",
  "entry": {
    "id": 1,
    "module_id": 1,
    "module_name": "Mathematics",
    "day_of_week": 0,
    "day_name": "Monday",
    "start_time": "10:00",
    "end_time": "12:00",
    "study_method": "Active Recall",
    "priority": 8,
    "created_at": "2024-01-15T10:30:00"
  }
}
```

**Error Response** (404 Not Found):
```json
{
  "error": "Not found"
}
```

---

### 4. DELETE /timetable/<id>
**Description**: Delete a specific timetable entry

**Request**:
```bash
curl -X DELETE http://localhost:5000/timetable/1 \
  -H "Cookie: session=<session_cookie>"
```

**Response** (204 No Content):
```
(Empty body)
```

**Error Response** (404 Not Found):
```json
{
  "error": "Not found"
}
```

---

## Data Structures

### Timetable Entry Object
```json
{
  "id": 1,
  "module_id": 1,
  "module_name": "Module Name",
  "day_of_week": 0,
  "day_name": "Monday",
  "start_time": "09:00",
  "end_time": "11:00",
  "study_method": "Revision",
  "priority": 10,
  "created_at": "2024-01-15T10:30:00"
}
```

### Study Methods
- Revision
- Practice Questions
- Active Recall
- Spaced Repetition
- Note-taking
- Group Study

### Day of Week Mapping
- 0: Monday
- 1: Tuesday
- 2: Wednesday
- 3: Thursday
- 4: Friday
- 5: Saturday
- 6: Sunday

---

## Algorithm Overview

### Priority Calculation
```
priority = ((difficulty + challenge) / 2) * 2
Range: 1-10 (where 10 is highest priority)
```

### Sessions Per Week
```
study_sessions = max(2, int(priority / 2.5))
- Priority 1-2.5: 2 sessions
- Priority 2.6-5: 2-3 sessions
- Priority 5.1-7.5: 3-4 sessions
- Priority 7.6-10: 4+ sessions
```

### Learning Style Study Methods

**Gamer**: Practice Questions, Active Recall, Spaced Repetition
**Visual**: Note-taking, Revision, Active Recall
**Auditory**: Group Study, Active Recall, Revision
**Kinesthetic**: Practice Questions, Active Recall, Spaced Repetition
**Balanced**: Mix of all methods

### Time Slot Allocation

**Standard Learning Styles**:
- 09:00-11:00 (Morning)
- 11:30-13:30 (Late Morning)
- 14:00-16:00 (Afternoon)
- 16:30-18:30 (Late Afternoon)
- 19:00-21:00 (Evening)

**Gamer Style** (more frequent, shorter):
- 09:00-10:30
- 10:45-12:15
- 13:00-14:30
- 14:45-16:15
- 17:00-18:30
- 19:00-20:30

---

## Example Usage

### Generate Timetable for Balanced Learner with 3 Modules

**Step 1: Get modules**
```bash
curl -X GET http://localhost:5000/modules
```

**Step 2: Generate timetable**
```bash
curl -X POST http://localhost:5000/generate-timetable \
  -H "Content-Type: application/json" \
  -d '{}'
```

**Step 3: View generated timetable**
```bash
curl -X GET http://localhost:5000/timetable
```

**Step 4: Update a specific session**
```bash
curl -X PUT http://localhost:5000/timetable/1 \
  -H "Content-Type: application/json" \
  -d '{
    "start_time": "10:00",
    "end_time": "12:00"
  }'
```

**Step 5: Delete a session**
```bash
curl -X DELETE http://localhost:5000/timetable/1
```

---

## Notes

- Generating a new timetable clears all previous entries
- All timestamps are in UTC (ISO 8601 format)
- Sessions are automatically spread across the week
- High-priority modules get more study sessions
- Study methods match the user's learning style
- Each session is typically 2-3 hours (1.5-2 hours for Gamers)

