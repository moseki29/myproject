# 🚀 Study Assistant - Quick Start Guide

## Setup Instructions

### Step 1: Install Python Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Directory Structure
The app expects the following structure:

```
StudyAssistantApp/
├── app.py
├── requirements.txt
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── signup.html
│   ├── dashboard.html
│   ├── setup_modules.html
│   └── admin_dashboard.html
├── static/
│   └── service_worker.js
└── study_assistant.db (auto-created)
```

### Step 3: Create Templates Directory
Since the project structure may not have proper template directories, the app will work with templates in the root as fallback, but ideally:

```bash
# Create directories
mkdir templates
mkdir static
```

### Step 4: Run the Application
```bash
python app.py
```

The app will:
1. Create SQLite database automatically
2. Create admin user (admin@studyassistant.com / admin123)
3. Start on http://localhost:5000

### Step 5: Access the App
- **Regular User**: Go to /signup to create account
- **Admin User**: Use credentials above or create new admin account

---

## Important Notes

### Template Files Location
If you get "TemplateNotFound" errors, move template files from root to `templates/` folder:
- `templates_base.html` → `templates/base.html`
- `templates_login.html` → `templates/login.html`
- `templates_signup.html` → `templates/signup.html`
- `templates_dashboard.html` → `templates/dashboard.html`
- `templates_setup_modules.html` → `templates/setup_modules.html`
- `templates_admin_dashboard.html` → `templates/admin_dashboard.html`

### Static Files Location
Move `static_service_worker.js` → `static/service_worker.js`

### Database Reset
To reset the database and start fresh:
```bash
# Delete the database file
del study_assistant.db

# Run app again - it will recreate everything
python app.py
```

---

## Troubleshooting

### Issue: Module not found errors
**Solution**: Install with `pip install -r requirements.txt`

### Issue: Template not found
**Solution**: Create proper directory structure (see Step 3)

### Issue: Port 5000 already in use
**Solution**: Modify `app.py` line to use different port:
```python
app.run(debug=True, host='0.0.0.0', port=5001)  # Change 5001 to your port
```

### Issue: Database locked
**Solution**: Restart the application

---

## Default Admin Account
```
Email: admin@studyassistant.com
Password: admin123
```

⚠️ **Important**: Change this password before deploying to production!

---

## Features Overview

### 🔐 Authentication
- Sign up with email and password
- Select learning style during signup
- Secure login system

### 📚 Module Management
- Add modules with difficulty ratings
- Rate challenge level
- Set target grades
- Color-code modules

### 📊 Study Tracking
- Log study sessions
- Track effectiveness
- Monitor progress
- View statistics

### 🎯 Personalization
- Customize by learning style
- Smart timetable generation
- Study method recommendations

### 📱 Responsive Design
- Works on mobile and desktop
- Offline support with Service Worker
- Touch-friendly UI

### 👨‍💼 Admin Features
- View all users
- Monitor study activity
- User statistics
- System logs

---

## API Endpoints Quick Reference

**Authentication:**
- POST /login
- POST /signup
- GET /logout

**Modules:**
- GET /modules
- POST /setup-modules
- GET /module/<id>
- PUT /module/<id>
- DELETE /module/<id>

**Study Sessions:**
- POST /study-session
- GET /study-sessions

**Analytics:**
- GET /api/analytics

**Admin:**
- GET /admin/dashboard
- GET /api/admin/users
- GET /api/admin/user/<id>/stats

---

## Next Steps

1. **Test the app**: Create account and add modules
2. **Log study sessions**: Start tracking your studying
3. **Check analytics**: See your progress on dashboard
4. **Try admin panel**: View user statistics
5. **Test offline**: Try app without internet

---

For detailed documentation, see **README.md**

Happy studying! 📚✨
