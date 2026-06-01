# 📚 Study Assistant App

An intelligent study management system that helps students optimize their learning by:
- 📊 Weighting modules by difficulty and challenge level
- 🎯 Creating personalized study timetables based on learning style
- 📈 Tracking study progress and effectiveness
- 🔥 Maintaining study streaks with daily reminders
- 📱 Working offline after initial setup with Service Worker support
- 👨‍💼 Admin dashboard for monitoring user activity

## Features

### Core Features (Phase 1-2)
- ✅ User authentication (signup/login)
- ✅ Module management with difficulty rating
- ✅ Study session logging with effectiveness tracking
- ✅ Progress dashboard with analytics
- ✅ Database persistence with SQLite
- ✅ Responsive design (mobile & desktop)

### Personalization Features (Phase 3)
- 🎮 Student type profiles (Gamer, Visual, Auditory, Kinesthetic, Balanced)
- 📅 Smart timetable generation based on:
  - Module difficulty & challenge
  - Student learning style
  - Available study hours
- 🎓 Study method recommendations:
  - Revision
  - Practice Questions
  - Active Recall
  - Spaced Repetition
  - Note-taking
  - Group Study

### Admin Features
- 👥 View all users and their statistics
- 📊 Monitor study activity across platform
- 🔍 User progress tracking
- 📋 Admin action logging

### Offline Support (Phase 4)
- 📡 Service Worker for offline caching
- 💾 Local data persistence with IndexedDB
- 🔄 Automatic sync when online
- 📚 Offline access to timetables and modules

---

## Quick Start

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Installation

1. **Clone/Download the project**
   ```bash
   cd StudyAssistantApp
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python app.py
   ```

4. **Access the app**
   - Open browser: `http://localhost:5000`
   - Demo credentials:
     - Email: `admin@studyassistant.com`
     - Password: `admin123`

---

## Project Structure

```
StudyAssistantApp/
├── app.py                  # Main Flask application
├── requirements.txt        # Python dependencies
├── templates/
│   ├── base.html          # Base template with styling
│   ├── login.html         # Login page
│   ├── signup.html        # Sign up page
│   ├── dashboard.html     # Main dashboard
│   ├── setup_modules.html # Module setup
│   └── admin_dashboard.html # Admin panel
├── static/
│   └── service_worker.js  # Offline support
└── study_assistant.db     # SQLite database (auto-created)
```

---

## Database Schema

### Users Table
```
- id (PK)
- email (unique)
- password_hash
- name
- student_type (Gamer, Visual, Auditory, Kinesthetic, Balanced)
- is_admin
- created_at
```

### Modules Table
```
- id (PK)
- user_id (FK)
- name
- code
- credits
- difficulty (1-5)
- challenge (1-5)
- target_grade
- color (hex)
- created_at, updated_at
```

### Study Sessions Table
```
- id (PK)
- user_id (FK)
- module_id (FK)
- date
- duration_mins
- study_method
- effectiveness (1-5)
- notes
- topics_covered
- created_at
```

### Timetables Table
```
- id (PK)
- user_id (FK)
- module_id (FK)
- day_of_week (0-6)
- start_time (HH:MM)
- end_time (HH:MM)
- study_method
- priority
- created_at
```

### Admin Logs Table
```
- id (PK)
- admin_id (FK)
- action
- target_user_id
- details
- timestamp
```

---

## API Endpoints

### Authentication
- `POST /signup` - Create new account
- `POST /login` - User login
- `GET /logout` - User logout

### Modules
- `GET /modules` - Get user's modules
- `POST /setup-modules` - Add new module
- `GET /module/<id>` - Get module details
- `PUT /module/<id>` - Update module
- `DELETE /module/<id>` - Delete module

### Study Sessions
- `POST /study-session` - Log study session
- `GET /study-sessions` - Get user's study sessions
- `GET /study-sessions?module_id=1&days=30` - Filter by module and time period

### Analytics
- `GET /api/analytics` - Get user analytics (total hours, streak, sessions, effectiveness)

### Admin
- `GET /admin/dashboard` - Admin dashboard
- `GET /api/admin/users` - Get all users
- `GET /api/admin/user/<id>/stats` - Get specific user stats

---

## Usage Guide

### 1. Sign Up
1. Click "Sign Up" button
2. Enter name, email, password
3. Select your learning style
4. Create account

### 2. Add Modules
1. Go to "Modules" or "Add Your First Module"
2. Fill in module details:
   - Name: Subject name
   - Code: Module code
   - Credits: Credit hours
   - Difficulty: 1-5 scale (how hard is the content)
   - Challenge: 1-5 scale (how much effort required)
   - Target Grade: Your goal
   - Color: Visual identifier

### 3. Log Study Sessions
1. Go to Dashboard
2. Scroll to "Log Study Session"
3. Select module, date, duration
4. Choose study method
5. Rate effectiveness (1-5)
6. Add notes or topics covered
7. Submit

### 4. Track Progress
- View study hours, streak, and session count
- See module-specific statistics
- Monitor effectiveness trends

### 5. Customize Timetable
- Auto-generated timetables appear based on module difficulty
- Manually adjust times if needed
- Export to calendar format

---

## Student Type Explanations

- **Gamer**: Prefers gamified learning, challenges, rewards system
- **Visual**: Learns best with diagrams, charts, color-coded materials
- **Auditory**: Prefers listening, discussion, podcasts
- **Kinesthetic**: Learns by doing, hands-on practice, experiments
- **Balanced**: Mix of all learning styles

Each type gets tailored:
- Study method recommendations
- Timetable layout and structure
- Progress tracking format
- Notification style

---

## Difficulty vs Challenge

- **Difficulty (1-5)**: How hard is the *content*?
  - 1: Basic prerequisites only
  - 3: Standard curriculum
  - 5: Advanced, requires deep understanding

- **Challenge (1-5)**: How much *effort* is required?
  - 1: Light workload
  - 3: Moderate workload
  - 5: Heavy workload with complex problems

Example: Math can have high difficulty (complex concepts) but low challenge (straightforward problems), or vice versa.

---

## Offline Features

### How It Works
1. Service Worker caches essential pages and resources
2. When offline, app serves cached content
3. Study sessions logged offline are stored locally
4. When back online, automatically syncs to server

### What Works Offline
- ✅ View cached modules and timetables
- ✅ Log study sessions (queued for sync)
- ✅ View previous study history
- ✅ Access dashboard (cached data)

### What Requires Internet
- ❌ Sync study sessions to server
- ❌ Load fresh user data
- ❌ Access admin features

---

## Admin Features

### Access Admin Dashboard
1. Login with admin account or admin-promoted user
2. Click "Admin" in navigation

### Admin Capabilities
- 👥 View all registered users
- 📊 Check user statistics (modules, sessions, study hours)
- 🔍 Monitor total platform usage
- 📋 View action logs
- ⚙️ User management (future: suspend, reset password)

---

## Configuration

### Environment Variables (optional)
Create `.env` file in project root:
```
FLASK_ENV=production
SECRET_KEY=your-secret-key-here
JWT_SECRET=your-jwt-secret-here
```

### Database Location
By default, SQLite database is created in project root as `study_assistant.db`. To change:
```python
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///path/to/database.db'
```

---

## Troubleshooting

### Database Issues
- Delete `study_assistant.db` to start fresh
- Run `python app.py` to recreate database

### Login Issues
- Clear browser cookies
- Try incognito/private browsing
- Use demo credentials: admin@studyassistant.com / admin123

### Offline Not Working
- Check browser supports Service Workers (all modern browsers)
- Check if SSL is enabled (localhost works without SSL)
- Check browser's offline storage permissions

### Module Not Showing in Timetable
- Ensure module has valid difficulty and challenge ratings
- Check module is not archived or deleted
- Verify user is logged in

---

## Future Enhancements (Phase 5+)

- 🤖 AI-powered study recommendations
- 📱 Mobile app (React Native)
- 🔔 Push notifications
- 📊 Advanced predictive analytics
- 👥 Study group collaboration
- 🎮 Gamification with points/badges
- 📚 Integrated study resources library
- 🎯 Smart deadline alerts
- 📈 Performance predictions
- 🌙 Dark mode

---

## Support

For issues, questions, or feature requests, please refer to the documentation or contact the development team.

---

## License

This project is open source and available under the MIT License.

---

**Happy Studying! 📚✨**
