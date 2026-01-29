# Submission Guide - GitHub Webhook Assignment

This guide explains how to set up and submit the two required repositories for the assessment.

## Overview

You need to create **TWO separate GitHub repositories**:

1. **action-repo** - A dummy repository that triggers GitHub webhooks
2. **webhook-repo** - The Flask application that receives and displays webhook events

## Repository 1: action-repo (GitHub Actions Repository)

### Purpose
This is a dummy repository that will trigger GitHub webhooks when you perform actions like push, pull requests, and merges.

### Setup Steps

1. **Create the repository on GitHub:**
   ```bash
   # On GitHub.com, create a new repository named "action-repo"
   # Initialize with a README
   ```

2. **Clone it locally:**
   ```bash
   git clone https://github.com/YOUR_USERNAME/action-repo.git
   cd action-repo
   ```

3. **Add some basic files (optional but recommended):**
   ```bash
   echo "# Action Repository" > README.md
   echo "print('Hello World')" > main.py
   echo "*.pyc" > .gitignore
   git add .
   git commit -m "Initial commit"
   git push origin main
   ```

4. **Configure webhook (after webhook-repo is deployed):**
   - Go to repository Settings → Webhooks → Add webhook
   - **Payload URL:** `https://your-ngrok-url.ngrok.io/webhook/receiver` (or your deployed URL)
   - **Content type:** `application/json`
   - **Events:** Select "Pushes" and "Pull requests"
   - **Active:** ✅ Checked
   - Click "Add webhook"

### Repository Structure
```
action-repo/
├── README.md
├── main.py
├── .gitignore
└── (any other files you want to test with)
```

### What to Submit
- GitHub repository URL: `https://github.com/YOUR_USERNAME/action-repo`

---

## Repository 2: webhook-repo (Webhook Receiver Application)

### Purpose
This is the Flask application that receives GitHub webhooks, stores them in MongoDB, and displays them in a UI.

### Setup Steps

1. **Create the repository on GitHub:**
   ```bash
   # On GitHub.com, create a new repository named "webhook-repo"
   ```

2. **Push this codebase to your webhook-repo:**
   ```bash
   cd tsk-public-assignment-webhook-repo-master
   
   # Initialize git if not already done
   git init
   
   # Add your remote repository
   git remote add origin https://github.com/YOUR_USERNAME/webhook-repo.git
   
   # Add all files
   git add .
   
   # Commit
   git commit -m "Initial webhook receiver implementation"
   
   # Push to GitHub
   git branch -M main
   git push -u origin main
   ```

### Repository Structure
```
webhook-repo/
├── app/
│   ├── __init__.py              # Flask app initialization with MongoDB config
│   ├── extensions.py            # MongoDB setup
│   ├── templates/
│   │   └── index.html           # UI dashboard with 15s polling
│   └── webhook/
│       ├── __init__.py
│       └── routes.py            # Webhook receiver and API endpoints
├── requirements.txt             # Python dependencies
├── run.py                       # Application entry point
├── test_webhook.py              # Test script for local testing
├── verify_setup.py              # Setup verification script
├── .gitignore                   # Git ignore patterns
├── .env.example                 # Environment variables template
├── README.md                    # Main documentation
├── QUICKSTART.md                # Quick start guide
├── ACTION_REPO_SETUP.md         # Guide for setting up action-repo
├── DEPLOYMENT.md                # Deployment guide
└── SUBMISSION_GUIDE.md          # This file
```

### What to Submit
- GitHub repository URL: `https://github.com/YOUR_USERNAME/webhook-repo`

---

## Complete Setup Workflow

### Step 1: Set Up webhook-repo Locally

```bash
# Install MongoDB
brew install mongodb-community
brew services start mongodb-community

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Verify setup
python verify_setup.py

# Run the application
python run.py
```

### Step 2: Expose Local Server (for testing)

```bash
# In a new terminal
brew install ngrok
ngrok http 5000

# Copy the HTTPS URL (e.g., https://abc123.ngrok.io)
```

### Step 3: Configure action-repo Webhook

1. Go to your action-repo on GitHub
2. Settings → Webhooks → Add webhook
3. Payload URL: `https://abc123.ngrok.io/webhook/receiver`
4. Content type: `application/json`
5. Events: Pushes, Pull requests
6. Save

### Step 4: Test the Integration

**Test Push Event:**
```bash
cd action-repo
echo "Test push" >> README.md
git add .
git commit -m "Test push event"
git push origin main
```

**Test Pull Request Event:**
```bash
git checkout -b feature-test
echo "Feature" >> test.txt
git add .
git commit -m "Add feature"
git push origin feature-test
# Create PR on GitHub
```

**Test Merge Event:**
```bash
# Merge the PR on GitHub
# This will trigger a merge event
```

### Step 5: Verify Events in UI

Open `http://127.0.0.1:5000/webhook/` and verify:
- ✅ Events appear in the UI
- ✅ Correct format: "{author} pushed to {branch} on {timestamp}"
- ✅ Dates are properly formatted (e.g., "29th January 2026 - 10:30 AM UTC")
- ✅ No duplicate events displayed
- ✅ UI refreshes every 15 seconds
- ✅ New events appear at the top

---

## Key Features Implemented

### 1. Proper Code Quality ✅
- Comprehensive documentation and comments
- Clear variable names and function signatures
- Proper indentation and formatting
- Type hints where applicable
- Error handling and logging

### 2. Date Format Handling ✅
- Dates stored in UTC in MongoDB
- Formatted as: "29th January 2026 - 10:30 AM UTC"
- Proper ordinal suffixes (1st, 2nd, 3rd, 4th, etc.)
- Consistent timezone handling

### 3. Duplicate Prevention ✅
- Events tracked by unique `request_id`
- Database checks prevent duplicate storage
- UI tracks displayed events to prevent re-rendering
- Uses `since` parameter to fetch only new events after initial load

### 4. Event Formats ✅

**Push:**
```
"John Doe" pushed to "main" on 29th January 2026 - 10:30 AM UTC
```

**Pull Request:**
```
"Jane Smith" submitted a pull request from "feature-login" to "main" on 29th January 2026 - 09:00 AM UTC
```

**Merge (Brownie Points!):**
```
"Jane Smith" merged branch "feature-login" to "main" on 29th January 2026 - 02:00 PM UTC
```

### 5. MongoDB Schema ✅
```json
{
  "action_type": "push | pull_request | merge",
  "author": "username",
  "from_branch": "source-branch",
  "to_branch": "target-branch",
  "timestamp": "2026-01-29T10:30:00.000Z",
  "request_id": "unique-commit-or-pr-id"
}
```

### 6. UI Features ✅
- Auto-refresh every 15 seconds
- Clean, minimal design
- Color-coded event types
- "NEW" badge for recent events
- Smooth animations
- Error handling and display
- Responsive layout

---

## Submission Checklist

Before submitting, ensure:

- [ ] **action-repo** is created and public on GitHub
- [ ] **webhook-repo** is created and public on GitHub
- [ ] Both repositories have proper README files
- [ ] webhook-repo contains all the code from this folder
- [ ] Code has proper comments and documentation
- [ ] Webhook is configured in action-repo settings
- [ ] You've tested all three event types (push, PR, merge)
- [ ] UI displays events correctly with proper date format
- [ ] No duplicate events are displayed
- [ ] MongoDB is properly configured
- [ ] requirements.txt includes all dependencies

---

## Submission Form

When submitting, provide:

1. **action-repo URL:**
   ```
   https://github.com/YOUR_USERNAME/action-repo
   ```

2. **webhook-repo URL:**
   ```
   https://github.com/YOUR_USERNAME/webhook-repo
   ```

3. **Optional: Deployed webhook URL** (if deployed to cloud):
   ```
   https://your-app.herokuapp.com/webhook/
   ```

---

## Troubleshooting

### Webhook not receiving events
- Check ngrok is running
- Verify webhook URL in GitHub settings
- Check GitHub webhook delivery logs
- Ensure Flask app is running

### Events not displaying in UI
- Check MongoDB is running: `brew services list`
- Verify events are stored: `mongo github_webhooks --eval "db.events.find()"`
- Check browser console for errors
- Verify `/webhook/events` endpoint returns data

### Date format issues
- Dates are stored in UTC in MongoDB
- JavaScript formats them for display
- Check browser timezone settings

### Duplicate events
- Each event has unique `request_id`
- Database prevents duplicate storage
- UI tracks displayed events with Set

---

## Additional Resources

- **Quick Start:** See `QUICKSTART.md`
- **Deployment:** See `DEPLOYMENT.md`
- **Action Repo Setup:** See `ACTION_REPO_SETUP.md`
- **Main Documentation:** See `README.md`

---

## Support

If you encounter issues:

1. Run verification script: `python verify_setup.py`
2. Check application logs
3. Test with sample data: `python test_webhook.py`
4. Review GitHub webhook delivery logs
5. Check MongoDB connection

---

## Good Luck! 🚀

Remember:
- Code quality matters
- Date formatting is important
- Prevent duplicates
- Test all three event types
- Merge events = brownie points!

Your submission will be evaluated on:
- ✅ Correct implementation
- ✅ Code quality and documentation
- ✅ Proper date handling
- ✅ No duplicate displays
- ✅ Clean UI design
- ✅ Working webhook integration
