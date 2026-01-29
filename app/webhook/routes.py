"""
Webhook Routes Module

This module handles GitHub webhook events and provides API endpoints
for retrieving stored events from MongoDB.

Supported Events:
    - Push: Triggered when code is pushed to a repository
    - Pull Request: Triggered when a PR is opened
    - Merge: Triggered when a PR is merged (closed + merged flag)
"""

from flask import Blueprint, request, jsonify, render_template
from datetime import datetime
import logging
from app.extensions import mongo

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create Blueprint for webhook routes
webhook = Blueprint('Webhook', __name__, url_prefix='/webhook')


@webhook.route('/receiver', methods=["POST"])
def receiver():
    """
    Webhook receiver endpoint for GitHub events.
    
    This endpoint receives POST requests from GitHub webhooks,
    processes the payload, and stores relevant event data in MongoDB.
    
    Returns:
        JSON response with status message and appropriate HTTP status code
        
    Expected Headers:
        X-GitHub-Event: The type of GitHub event (push, pull_request, etc.)
        
    Response Codes:
        200: Event processed successfully
        400: Invalid payload or missing required data
        500: Internal server error
    """
    try:
        # Extract payload and headers from request
        payload = request.json
        headers = request.headers
        
        # Get the event type from GitHub-specific header
        event_type = headers.get('X-GitHub-Event')
        
        # Validate request has required data
        if not event_type or not payload:
            logger.warning("Received invalid webhook payload")
            return jsonify({"error": "Invalid webhook payload"}), 400
        
        logger.info(f"Received {event_type} event from GitHub")
        
        # Process event based on type
        event_data = None
        
        if event_type == 'push':
            event_data = process_push_event(payload)
        elif event_type == 'pull_request':
            event_data = process_pull_request_event(payload)
        else:
            # Event type not tracked, but return success
            logger.info(f"Event type '{event_type}' not tracked")
            return jsonify({"message": "Event type not tracked"}), 200
        
        # Store event in MongoDB if processing was successful
        if event_data:
            # Check for duplicate events using request_id
            existing_event = mongo.db.events.find_one({
                'request_id': event_data['request_id'],
                'action_type': event_data['action_type']
            })
            
            if existing_event:
                logger.info(f"Duplicate event detected: {event_data['request_id']}")
                return jsonify({"message": "Duplicate event ignored"}), 200
            
            # Insert new event into database
            mongo.db.events.insert_one(event_data)
            logger.info(f"Event stored successfully: {event_data['action_type']}")
            return jsonify({"message": "Event received successfully"}), 200
        
        return jsonify({"message": "Event not processed"}), 200
        
    except Exception as e:
        # Log error with full details for debugging
        logger.error(f"Error processing webhook: {str(e)}", exc_info=True)
        return jsonify({"error": "Internal server error"}), 500


def process_push_event(payload):
    """
    Process push events from GitHub webhooks.
    
    Extracts relevant information from push event payload and formats
    it for storage in MongoDB.
    
    Args:
        payload (dict): GitHub push event payload
        
    Returns:
        dict: Formatted event data with the following structure:
            - action_type: 'push'
            - author: Name of the person who pushed
            - to_branch: Target branch name
            - from_branch: None (not applicable for push)
            - timestamp: UTC timestamp of event processing
            - request_id: Unique commit ID
            
    Format: {author} pushed to {to_branch} on {timestamp}
    Example: "John Doe" pushed to "main" on 29th January 2026 - 10:30 AM UTC
    """
    # Extract branch name from ref (refs/heads/branch-name)
    ref = payload.get('ref', '')
    branch = ref.replace('refs/heads/', '') if ref.startswith('refs/heads/') else ref
    
    # Get pusher information
    pusher = payload.get('pusher', {})
    author_name = pusher.get('name', 'Unknown')
    
    # Get commit ID for uniqueness
    head_commit = payload.get('head_commit', {})
    commit_id = head_commit.get('id', '')
    
    # Build event data structure
    event_data = {
        'action_type': 'push',
        'author': author_name,
        'to_branch': branch,
        'from_branch': None,  # Not applicable for push events
        'timestamp': datetime.utcnow(),  # Store in UTC for consistency
        'request_id': commit_id
    }
    
    logger.debug(f"Processed push event: {author_name} -> {branch}")
    return event_data


def process_pull_request_event(payload):
    """
    Process pull request events from GitHub webhooks.
    
    Handles both PR creation (opened) and PR merge (closed + merged).
    Other PR actions (synchronize, reopened, etc.) are ignored.
    
    Args:
        payload (dict): GitHub pull_request event payload
        
    Returns:
        dict or None: Formatted event data or None if action not tracked
            - action_type: 'pull_request' or 'merge'
            - author: Username of PR creator
            - from_branch: Source branch name
            - to_branch: Target branch name
            - timestamp: UTC timestamp of event processing
            - request_id: Unique PR ID
            
    Formats:
        Pull Request: {author} submitted a pull request from {from_branch} to {to_branch} on {timestamp}
        Merge: {author} merged branch {from_branch} to {to_branch} on {timestamp}
        
    Examples:
        "Jane Smith" submitted a pull request from "feature-login" to "main" on 29th January 2026 - 09:00 AM UTC
        "Jane Smith" merged branch "feature-login" to "main" on 29th January 2026 - 02:00 PM UTC
    """
    # Extract PR details from payload
    pr = payload.get('pull_request', {})
    action = payload.get('action', '')
    
    # Determine action type based on PR state
    if action == 'closed' and pr.get('merged', False):
        # PR was merged (brownie points!)
        action_type = 'merge'
    elif action == 'opened':
        # New PR was created
        action_type = 'pull_request'
    else:
        # Other actions not tracked (synchronize, reopened, edited, etc.)
        logger.debug(f"PR action '{action}' not tracked")
        return None
    
    # Extract user information
    user = pr.get('user', {})
    author_name = user.get('login', 'Unknown')
    
    # Extract branch information
    head = pr.get('head', {})
    base = pr.get('base', {})
    from_branch = head.get('ref', 'Unknown')
    to_branch = base.get('ref', 'Unknown')
    
    # Get PR ID for uniqueness
    pr_id = str(pr.get('id', ''))
    
    # Build event data structure
    event_data = {
        'action_type': action_type,
        'author': author_name,
        'from_branch': from_branch,
        'to_branch': to_branch,
        'timestamp': datetime.utcnow(),  # Store in UTC for consistency
        'request_id': pr_id
    }
    
    logger.debug(f"Processed {action_type} event: {author_name} ({from_branch} -> {to_branch})")
    return event_data


@webhook.route('/events', methods=["GET"])
def get_events():
    """
    API endpoint to retrieve stored events from MongoDB.
    
    Fetches the latest events sorted by timestamp in descending order.
    Supports optional query parameters for filtering.
    
    Query Parameters:
        limit (int): Maximum number of events to return (default: 50, max: 100)
        since (str): ISO format timestamp to fetch events after this time
        
    Returns:
        JSON array of event objects with timestamps in ISO format
        
    Response Codes:
        200: Events retrieved successfully
        500: Database error
        
    Example Response:
        [
            {
                "action_type": "push",
                "author": "John Doe",
                "to_branch": "main",
                "from_branch": null,
                "timestamp": "2026-01-29T10:30:00.000Z",
                "request_id": "abc123..."
            }
        ]
    """
    try:
        # Get query parameters with defaults
        limit = min(int(request.args.get('limit', 50)), 100)  # Cap at 100
        since = request.args.get('since')
        
        # Build query filter
        query_filter = {}
        if since:
            try:
                # Parse ISO format timestamp
                since_dt = datetime.fromisoformat(since.replace('Z', '+00:00'))
                query_filter['timestamp'] = {'$gt': since_dt}
            except ValueError:
                logger.warning(f"Invalid 'since' parameter: {since}")
        
        # Fetch events from MongoDB
        events = list(mongo.db.events.find(
            query_filter,
            {'_id': 0}  # Exclude MongoDB internal _id field
        ).sort('timestamp', -1).limit(limit))
        
        # Format timestamps to ISO 8601 format for JSON serialization
        for event in events:
            if 'timestamp' in event and isinstance(event['timestamp'], datetime):
                # Convert to ISO format with 'Z' suffix for UTC
                event['timestamp'] = event['timestamp'].strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'
        
        logger.info(f"Retrieved {len(events)} events from database")
        return jsonify(events), 200
        
    except Exception as e:
        # Log error with full details
        logger.error(f"Error fetching events: {str(e)}", exc_info=True)
        return jsonify({"error": "Failed to fetch events"}), 500


@webhook.route('/', methods=["GET"])
def index():
    """
    Serve the main UI dashboard page.
    
    Returns:
        Rendered HTML template for the webhook events dashboard
    """
    return render_template('index.html')
