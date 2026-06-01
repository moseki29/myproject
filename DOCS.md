# 📚 Study Assistant - Comprehensive Guide

## Table of Contents
1. [Installation](#installation)
2. [Features](#features)
3. [Usage Guide](#usage-guide)
4. [API Documentation](#api-documentation)
5. [Database Schema](#database-schema)
6. [Configuration](#configuration)
7. [Deployment](#deployment)
8. [Troubleshooting](#troubleshooting)

---

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- Modern web browser (Chrome, Firefox, Safari, Edge)

### Local Development Setup

#### 1. Clone/Download Project
```bash
cd StudyAssistantApp
```

#### 2. Create Virtual Environment (Recommended)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

#### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

#### 4. Setup Project Structure
```bash
python setup.py
```

This will:
- Create `templates/` directory
- Create `static/` directory
- Move template files to proper locations
- Move static files to proper locations

#### 5. Run Application
```bash
python app.py
```

The server will start at `http://localhost:5000`

#### 6. Access the Application
- Open browser to `http://localhost:5000`
- Create account or use demo credentials:
  - Email: `admin@studyassistant.com`
  - Password: `admin123`

---

## Features

### 🔐 Authentication & User Management
- **Sign Up**: Create account with email, password, and learning style
- **Secure Login**: Session-based authentication
- **Profile Management**: View and update user information
- **Learning Styles**: 5 types (Gamer, Visual, Auditory, Kinesthetic, Balanced)

### 📚 Module Management
- **Add Modules**: Create study modules with:
  - Module name and code
  - Credit hours
  - Difficulty rating (1-5): How hard is the content?
  - Challenge rating (1-5): How much effort is required?
  - Target grade
  - Color coding
- **Bulk Import**: CSV import for multiple modules (future feature)
- **Edit/Delete**: Modify module information anytime

### 📝 Study Session Tracking
- **Log Sessions**: Record study sessions with:
  - Module being studied
  - Study duration
  - Study method (Revision, Practice Questions, Active Recall, etc.)
  - Effectiveness rating (1-5)
  - Topics covered
  - Optional notes
- **History**: View all past study sessions
- **Filtering**: Filter by module, date range, or method

### 📊 Progress Analytics
- **Dashboard Stats**: 
  - Total study hours
  - Study streak (consecutive study days)
  - Total sessions logged
  - Average effectiveness rating
- **Module Analytics**:
  - Time spent per module
  - Session count per module
  - Average effectiveness per module
- **Trends**: Visual representation of study patterns

### 🎯 Personalized Timetables
- **Auto-Generation**: Smart timetable based on:
  - Module difficulty and challenge
  - Student learning style
  - Available study hours
- **Customization**: Adjust timetable to personal schedule
- **Study Methods**: Different methods for different modules

### 📱 Offline Support
- **Service Worker**: App works offline after initial load
- **Local Storage**: Data persists locally
- **Sync**: Automatic sync when connection restored
- **Caching**: Essential pages cached for offline access

### 👨‍💼 Admin Dashboard
- **User Management**: View all registered users
- **Statistics**: Monitor platform usage
  - Total modules created
  - Total study sessions
  - Active users
- **User Details**: View individual user statistics
  - Modules enrolled
  - Study sessions completed
  - Total study hours
  - Last activity

---

## Usage Guide

### Getting Started

#### Step 1: Create Account
1. Click "Sign Up" on homepage
2. Enter:
   - Full name
   - Email address
   - Password (min 8 characters recommended)
   - Select your learning style
3. Click "Create Account"

#### Step 2: Add Your Modules
1. Go to "Modules" or "Add Your First Module"
2. Fill in module details:
   - **Name**: Subject name (e.g., "Calculus I")
   - **Code**: Module code (e.g., "MATH101")
   - **Credits**: Credit hours (typically 1-4)
   - **Difficulty**: 1-5 scale
     - 1: Basic, foundational concepts
     - 3: Standard curriculum
     - 5: Advanced, complex topics
   - **Challenge**: 1-5 scale
     - 1: Light workload, simple assessments
     - 3: Moderate workload
     - 5: Heavy workload, complex problems
   - **Target Grade**: Your goal grade
   - **Color**: Visual identifier
3. Click "Add Module"
4. Repeat for each module

#### Step 3: Log Study Sessions
1. Go to Dashboard
2. Scroll to "Log Study Session"
3. Fill in:
   - **Module**: Select from dropdown
   - **Date**: When did you study?
   - **Duration**: How many minutes?
   - **Study Method**: What did you do?
   - **Effectiveness**: How well did it go? (1-5)
   - **Topics**: What topics did you cover?
   - **Notes**: Any observations?
4. Click "Log Study Session"

#### Step 4: Track Progress
1. Dashboard shows:
   - Total hours studied
   - Current study streak 🔥
   - Number of sessions
   - Average effectiveness
2. Click on modules to see detailed statistics
3. Use analytics to identify:
   - Most effective study methods
   - Modules needing more attention
   - Optimal study times

### Using Study Methods

#### 📖 Revision
- Review previously learned material
- Re-read notes and textbooks
- Best for reinforcement

#### ❓ Practice Questions
- Complete problem sets
- Do past exam papers
- Test your knowledge

#### 🧠 Active Recall
- Try to remember without looking
- Recall facts and concepts
- Cover answers and test yourself

#### 🔄 Spaced Repetition
- Review at increasing intervals
- Revisit old material periodically
- Prevents forgetting

#### 📝 Note-taking
- Create new notes
- Summarize key concepts
- Organize information

#### 👥 Group Study
- Study with others
- Discuss concepts
- Explain to others

### Customizing Your Profile

#### Change Learning Style
(Future feature) - Currently set during signup

#### Update Modules
1. Go to Modules
2. Click "Edit" on module card
3. Update information
4. Click "Save"

#### Delete a Module
1. Go to Modules
2. Click "Delete" on module card
3. Confirm deletion

---

## API Documentation

All API endpoints accept and return JSON format.

### Authentication Endpoints

#### Sign Up
```
POST /signup
Content-Type: application/json

{
  "name": "John Doe",
  "email": "john@example.com",
  "password": "secure_password",
  "student_type": "Visual"
}

Response: 201 Created
{
  "message": "Signup successful",
  "user": {
    "id": 1,
    "email": "john@example.com",
    "name": "John Doe",
    "student_type": "Visual",
    "is_admin": false,
    "created_at": "2024-01-15T10:30:00"
  }
}
```

#### Login
```
POST /login
Content-Type: application/json

{
  "email": "john@example.com",
  "password": "secure_password"
}

Response: 200 OK
{
  "message": "Login successful",
  "user": {...}
}
```

#### Logout
```
GET /logout
Response: 302 Redirect to /login
```

### Module Endpoints

#### Get All Modules
```
GET /modules
Response: 200 OK
[
  {
    "id": 1,
    "name": "Calculus I",
    "code": "MATH101",
    "credits": 3,
    "difficulty": 4,
    "challenge": 3,
    "target_grade": "A",
    "color": "#3498db",
    "priority": 7.0,
    "created_at": "2024-01-15T10:30:00"
  }
]
```

#### Add Module
```
POST /setup-modules
Content-Type: application/json

{
  "name": "Physics I",
  "code": "PHY101",
  "credits": 4,
  "difficulty": 3,
  "challenge": 4,
  "target_grade": "B+",
  "color": "#e74c3c"
}

Response: 201 Created
{
  "message": "Module added",
  "module": {...}
}
```

#### Get Module
```
GET /module/<id>
Response: 200 OK
{
  "id": 1,
  "name": "Calculus I",
  ...
}
```

#### Update Module
```
PUT /module/<id>
Content-Type: application/json

{
  "difficulty": 5,
  "challenge": 4,
  "target_grade": "A+"
}

Response: 200 OK
{
  "message": "Module updated",
  "module": {...}
}
```

#### Delete Module
```
DELETE /module/<id>
Response: 204 No Content
```

### Study Session Endpoints

#### Log Study Session
```
POST /study-session
Content-Type: application/json

{
  "module_id": 1,
  "date": "2024-01-15",
  "duration_mins": 60,
  "study_method": "Practice Questions",
  "effectiveness": 4,
  "topics_covered": "Derivatives, Chain Rule",
  "notes": "Great session, understood concepts well"
}

Response: 201 Created
{
  "message": "Study session logged",
  "session": {
    "id": 1,
    "module_id": 1,
    "module_name": "Calculus I",
    "date": "2024-01-15",
    "duration_mins": 60,
    "study_method": "Practice Questions",
    "effectiveness": 4,
    "topics_covered": "Derivatives, Chain Rule",
    "notes": "Great session, understood concepts well",
    "created_at": "2024-01-15T15:30:00"
  }
}
```

#### Get Study Sessions
```
GET /study-sessions?module_id=1&days=30
Response: 200 OK
[
  {
    "id": 1,
    ...
  }
]

Query Parameters:
- module_id: Filter by module (optional)
- days: Show last N days (default: 30)
```

### Analytics Endpoints

#### Get User Analytics
```
GET /api/analytics?days=30
Response: 200 OK
{
  "total_hours": 12.5,
  "total_sessions": 15,
  "module_stats": {
    "Calculus I": {
      "hours": 5.0,
      "sessions": 6,
      "avg_effectiveness": 4.2
    }
  },
  "streak": 5,
  "avg_effectiveness": 4.0
}

Query Parameters:
- days: Look back N days (default: 30)
```

### Admin Endpoints

#### Admin Dashboard
```
GET /admin/dashboard
Response: 200 OK
(Renders admin dashboard HTML)
```

#### Get All Users
```
GET /api/admin/users
Response: 200 OK
[
  {
    "id": 1,
    "name": "John Doe",
    "email": "john@example.com",
    "student_type": "Visual",
    "is_admin": false,
    "created_at": "2024-01-15T10:30:00"
  }
]
```

#### Get User Statistics
```
GET /api/admin/user/<id>/stats
Response: 200 OK
{
  "user": {...},
  "modules_count": 5,
  "sessions_count": 20,
  "total_hours": 25.5,
  "modules": [...]
}
```

---

## Database Schema

### users
```sql
CREATE TABLE users (
  id INTEGER PRIMARY KEY AUTO_INCREMENT,
  email VARCHAR(120) UNIQUE NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  name VARCHAR(120) NOT NULL,
  student_type VARCHAR(50) NOT NULL,
  is_admin BOOLEAN DEFAULT FALSE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### modules
```sql
CREATE TABLE modules (
  id INTEGER PRIMARY KEY AUTO_INCREMENT,
  user_id INTEGER NOT NULL,
  name VARCHAR(200) NOT NULL,
  code VARCHAR(20) NOT NULL,
  credits INTEGER NOT NULL,
  difficulty INTEGER NOT NULL,
  challenge INTEGER NOT NULL,
  target_grade VARCHAR(10),
  color VARCHAR(7) DEFAULT '#3498db',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id)
);
```

### study_sessions
```sql
CREATE TABLE study_sessions (
  id INTEGER PRIMARY KEY AUTO_INCREMENT,
  user_id INTEGER NOT NULL,
  module_id INTEGER NOT NULL,
  date DATE NOT NULL,
  duration_mins INTEGER NOT NULL,
  study_method VARCHAR(50) NOT NULL,
  effectiveness INTEGER NOT NULL,
  notes TEXT,
  topics_covered VARCHAR(255),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id),
  FOREIGN KEY (module_id) REFERENCES modules(id)
);
```

### timetables
```sql
CREATE TABLE timetables (
  id INTEGER PRIMARY KEY AUTO_INCREMENT,
  user_id INTEGER NOT NULL,
  module_id INTEGER NOT NULL,
  day_of_week INTEGER NOT NULL,
  start_time VARCHAR(5) NOT NULL,
  end_time VARCHAR(5) NOT NULL,
  study_method VARCHAR(50) NOT NULL,
  priority INTEGER NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id),
  FOREIGN KEY (module_id) REFERENCES modules(id)
);
```

### admin_logs
```sql
CREATE TABLE admin_logs (
  id INTEGER PRIMARY KEY AUTO_INCREMENT,
  admin_id INTEGER NOT NULL,
  action VARCHAR(100) NOT NULL,
  target_user_id INTEGER,
  details TEXT,
  timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (admin_id) REFERENCES users(id)
);
```

---

## Configuration

### Environment Variables

Create `.env` file in project root:

```env
# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=True

# Security
SECRET_KEY=your-secret-key-min-32-chars-long
JWT_SECRET=your-jwt-secret-min-32-chars-long

# Database
DATABASE_URL=sqlite:///study_assistant.db

# Server
SERVER_PORT=5000
SERVER_HOST=0.0.0.0
```

### Configuration File (config.py)

The app uses different configurations:
- **Development**: Debug mode, SQLite database
- **Production**: No debug, can use PostgreSQL
- **Testing**: In-memory database

Select configuration via `FLASK_ENV`:
```bash
export FLASK_ENV=production
python app.py
```

---

## Deployment

### Production Checklist

#### 1. Security
- [ ] Change admin password
- [ ] Set strong SECRET_KEY and JWT_SECRET
- [ ] Enable HTTPS/SSL
- [ ] Set SESSION_COOKIE_SECURE = True
- [ ] Disable debug mode

#### 2. Database
- [ ] Migrate to PostgreSQL or MySQL
- [ ] Set up regular backups
- [ ] Test database restore

#### 3. Server
- [ ] Use Gunicorn or similar WSGI server
- [ ] Set up nginx reverse proxy
- [ ] Configure domain name
- [ ] Set up monitoring

#### 4. Performance
- [ ] Enable database connection pooling
- [ ] Configure caching headers
- [ ] Minify static files
- [ ] Enable gzip compression

### Deployment Options

#### Option 1: Heroku
```bash
# Install Heroku CLI
# Create Procfile:
web: gunicorn app:app

# Deploy
git push heroku main
```

#### Option 2: AWS EC2
1. Launch EC2 instance
2. Install Python, pip
3. Clone repository
4. Install dependencies
5. Run with Gunicorn + nginx

#### Option 3: DigitalOcean
1. Create droplet
2. SSH into droplet
3. Install dependencies
4. Clone and setup
5. Use systemd for management

#### Option 4: Docker
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "app:app"]
```

### Running in Production
```bash
# Using Gunicorn
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app

# Using nginx as reverse proxy
# Point nginx to localhost:5000
```

---

## Troubleshooting

### Common Issues

#### Issue: "ModuleNotFoundError: No module named 'flask'"
**Solution**: 
```bash
pip install -r requirements.txt
```

#### Issue: "TemplateNotFound"
**Solution**: Run setup script:
```bash
python setup.py
```

#### Issue: "Database is locked"
**Solution**:
- Restart application
- Check for multiple app instances
- Restart computer if persistent

#### Issue: "Port 5000 already in use"
**Solution**: Edit app.py:
```python
app.run(port=5001)  # Use different port
```

#### Issue: Admin account not created
**Solution**:
- Delete `study_assistant.db`
- Run `python app.py` again

#### Issue: Service Worker not caching
**Solution**:
- Clear browser cache
- Check browser supports Service Workers
- Verify `static/service_worker.js` exists

#### Issue: Study sessions not syncing offline
**Solution**:
- Check internet connection
- Verify browser supports IndexedDB
- Check browser console for errors

### Getting Help

1. Check browser console (F12 → Console tab) for errors
2. Check Flask output in terminal for exceptions
3. Verify file structure matches requirements
4. Try resetting database and starting fresh

---

## Future Enhancements

- [ ] 🤖 AI-powered study recommendations
- [ ] 📱 Mobile native app
- [ ] 🔔 Push notifications
- [ ] 📊 Advanced predictive analytics
- [ ] 👥 Study group collaboration
- [ ] 🎮 Gamification system
- [ ] 📚 Integrated study resources
- [ ] 🎯 Smart deadline alerts
- [ ] 🌙 Dark mode
- [ ] 📈 Performance predictions
- [ ] 🗣️ Multi-language support
- [ ] 🔗 Calendar integration (Google, Outlook)

---

## Support & Contact

For issues, questions, or feature requests:
- Check documentation thoroughly
- Search existing GitHub issues
- Create detailed bug reports
- Include error messages and steps to reproduce

---

**Last Updated**: January 2024
**Version**: 1.0.0
**License**: MIT
