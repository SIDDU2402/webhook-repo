#!/usr/bin/env python3
"""
Test script to simulate GitHub webhook events
Usage: python test_webhook.py
"""

import requests
import json
from datetime import datetime

WEBHOOK_URL = "http://127.0.0.1:5000/webhook/receiver"

def test_push_event():
    """Test a push event"""
    payload = {
        "ref": "refs/heads/main",
        "pusher": {
            "name": "Travis"
        },
        "head_commit": {
            "id": "abc123def456"
        }
    }
    
    headers = {
        "X-GitHub-Event": "push",
        "Content-Type": "application/json"
    }
    
    response = requests.post(WEBHOOK_URL, json=payload, headers=headers)
    print(f"Push Event: {response.status_code} - {response.json()}")

def test_pull_request_event():
    """Test a pull request opened event"""
    payload = {
        "action": "opened",
        "pull_request": {
            "id": 12345,
            "user": {
                "login": "Travis"
            },
            "head": {
                "ref": "feature-branch"
            },
            "base": {
                "ref": "main"
            },
            "merged": False
        }
    }
    
    headers = {
        "X-GitHub-Event": "pull_request",
        "Content-Type": "application/json"
    }
    
    response = requests.post(WEBHOOK_URL, json=payload, headers=headers)
    print(f"Pull Request Event: {response.status_code} - {response.json()}")

def test_merge_event():
    """Test a merge event (closed PR with merged=true)"""
    payload = {
        "action": "closed",
        "pull_request": {
            "id": 12346,
            "user": {
                "login": "Travis"
            },
            "head": {
                "ref": "dev"
            },
            "base": {
                "ref": "master"
            },
            "merged": True
        }
    }
    
    headers = {
        "X-GitHub-Event": "pull_request",
        "Content-Type": "application/json"
    }
    
    response = requests.post(WEBHOOK_URL, json=payload, headers=headers)
    print(f"Merge Event: {response.status_code} - {response.json()}")

if __name__ == "__main__":
    print("Testing GitHub Webhook Receiver...")
    print("-" * 50)
    
    try:
        test_push_event()
        test_pull_request_event()
        test_merge_event()
        print("-" * 50)
        print("✅ All tests completed!")
        print(f"Check the UI at: http://127.0.0.1:5000/webhook/")
    except requests.exceptions.ConnectionError:
        print("❌ Error: Could not connect to webhook server.")
        print("Make sure the Flask app is running: python run.py")
    except Exception as e:
        print(f"❌ Error: {str(e)}")
