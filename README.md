# GitHub Webhook Receiver

A production-ready Flask application that captures GitHub webhook events (Push, Pull Request, Merge) and displays them in a real-time dashboard with proper date formatting and duplicate prevention.

## 📋 Table of Contents

- [Features](#features)
- [Quick Start](#quick-start)
- [Documentation](#documentation)
- [Prerequisites](#prerequisites)
- [Setup Instructions](#setup-instructions)
- [API Endpoints](#api-endpoints)
- [GitHub Webhook Configuration](#github-webhook-configuration)
- [Event Display Formats](#event-display-formats)
- [Project Structure](#project-structure)
- [Code Quality](#code-quality)
- [Troubleshooting](#troubleshooting)

## ✨ Features

- ✅ **Webhook Receiver** - Captures GitHub events (Push, Pull Request, Merge)
- ✅ **MongoDB Storage** - Stores events with proper schema and indexes
- ✅ **Real-time UI** - Auto-refreshes every 15 seconds
- ✅ **Duplicate Prevention** - Database and UI-level duplicate detection
- ✅ **Proper Date Formatting** - "29th January 2026 - 10:30 AM UTC" format
- ✅ **Clean Design** - Minimal, modern interface with color-coded events
- ✅ **RESTful API** - Fetch events programmatically
- ✅ **Comprehensive Logging** - Track all webhook activities
- ✅ **Production Ready** - Error handling, validation, and security

## 🚀 Quick Start

```bash
# 1. Install MongoDB
brew install mongodb-community && brew services start mongodb-community

# 2. Setup Python environment
python3 -m venv venv && source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Setup database
python setup_mongodb.py

# 5. Run application
python run.py

# 6. Open UI
open http://127.0.0.1:5000/webhook/
```

See [QUICKSTART.md](QUICKSTART.md) for detailed instructions.

## 📚 Documentation

- **[QUICKSTART.md](QUICKSTART.md)** - Get started in 5 minutes
- **[SUBMISSION_GUIDE.md](SUBMISSION_GUIDE.md)** - Complete submission instructions
- **[ACTION_REPO_SETUP.md](ACTION_REPO_SETUP.md)** - Setup guide for action-repo
- **[DEPLOYMENT.md](DEPLOYMENT.md)** - Deploy to production
- **[CODE_QUALITY.md](CODE_QUALITY.md)** - Code quality documentation
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - System architecture and data flow
- **[IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)** - Complete implementation summary

## Prerequisites

- Python 3.7+
- MongoDB (running locally or remote)
- GitHub repository for testing webhooks

## Setup Instructions

### 1. Install MongoDB

**macOS:**
```bash
brew tap mongodb/brew
brew install mongodb-community
brew services start mongodb-community
```

**Linux:**
```bash
sudo apt-get install mongodb
sudo systemctl start mongodb
```

### 2. Setup Python Environment

Create and activate virtual environment:
```bash
pip install virtualenv
virtualenv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

Install dependencies:
```bash
pip install -r requirements.txt
```

### 3. Run the Application

```bash
python run.py
```

The application will start on `http://127.0.0.1:5000`

### 4. Access the UI

Open your browser and navigate to:
```
http://127.0.0.1:5000/webhook/
```

## API Endpoints

### Webhook Receiver
```
POST http://127.0.0.1:5000/webhook/receiver
```
Receives GitHub webhook events and stores them in MongoDB.

### Get Events
```
GET http://127.0.0.1:5000/webhook/events
```
Returns the latest 50 events from MongoDB in JSON format.

### UI Dashboard
```
GET http://127.0.0.1:5000/webhook/
```
Displays the web interface with real-time event monitoring.

## GitHub Webhook Configuration

### 1. Expose Local Server (for testing)

Use ngrok to expose your local server:
```bash
ngrok http 5000
```

Copy the HTTPS URL provided (e.g., `https://abc123.ngrok.io`)

### 2. Configure GitHub Webhook

1. Go to your GitHub repository
2. Navigate to **Settings** → **Webhooks** → **Add webhook**
3. Configure:
   - **Payload URL**: `https://your-ngrok-url.ngrok.io/webhook/receiver`
   - **Content type**: `application/json`
   - **Events**: Select individual events:
     - ✅ Pushes
     - ✅ Pull requests
   - **Active**: ✅ Checked

4. Click **Add webhook**

### 3. Test the Integration

- Make a push to your repository
- Create a pull request
- Merge a pull request
- Check the UI at `http://127.0.0.1:5000/webhook/` to see events appear

## MongoDB Schema

Events are stored with the following structure:

```json
{
  "action_type": "push | pull_request | merge",
  "author": "username",
  "from_branch": "source-branch",
  "to_branch": "target-branch",
  "timestamp": "2024-01-29T10:30:00Z",
  "request_id": "unique-id"
}
```

## Event Display Formats

**PUSH:**
```
{author} pushed to {to_branch} on {timestamp}
Example: "Travis" pushed to "staging" on January 29, 2024, 10:30 AM UTC
```

**PULL REQUEST:**
```
{author} submitted a pull request from {from_branch} to {to_branch} on {timestamp}
Example: "Travis" submitted a pull request from "staging" to "master" on January 29, 2024, 09:00 AM UTC
```

**MERGE:**
```
{author} merged branch {from_branch} to {to_branch} on {timestamp}
Example: "Travis" merged branch "dev" to "master" on January 29, 2024, 12:00 PM UTC
```

## Project Structure

```
webhook-repo/
├── app/
│   ├── __init__.py           # Flask app initialization
│   ├── extensions.py         # MongoDB setup
│   ├── templates/
│   │   └── index.html        # UI dashboard
│   └── webhook/
│       ├── __init__.py
│       └── routes.py         # Webhook endpoints
├── requirements.txt          # Python dependencies
├── run.py                    # Application entry point
└── README.md                 # This file
```

## Troubleshooting

**MongoDB Connection Error:**
- Ensure MongoDB is running: `brew services list` (macOS) or `sudo systemctl status mongodb` (Linux)
- Check connection string in `app/__init__.py`

**Webhook Not Receiving Events:**
- Verify ngrok is running and URL is correct in GitHub settings
- Check GitHub webhook delivery logs in repository settings
- Ensure Flask app is running

**UI Not Updating:**
- Check browser console for errors
- Verify `/webhook/events` endpoint returns data
- Ensure MongoDB has stored events

## Production Deployment

For production, use Gunicorn:

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 run:app
```

## License

MIT