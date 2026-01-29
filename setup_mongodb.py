#!/usr/bin/env python3
"""
MongoDB Setup Script

This script creates the necessary database and indexes for optimal performance.
Run this after installing MongoDB and before starting the application.

Usage:
    python setup_mongodb.py
"""

from pymongo import MongoClient, ASCENDING, DESCENDING
import sys

def setup_mongodb():
    """
    Set up MongoDB database and create indexes for optimal performance.
    """
    try:
        # Connect to MongoDB
        print("Connecting to MongoDB...")
        client = MongoClient('mongodb://localhost:27017/', serverSelectionTimeoutMS=5000)
        
        # Test connection
        client.server_info()
        print("✅ Connected to MongoDB successfully")
        
        # Get or create database
        db = client['github_webhooks']
        print(f"✅ Using database: github_webhooks")
        
        # Get or create collection
        events_collection = db['events']
        print(f"✅ Using collection: events")
        
        # Create indexes for better query performance
        print("\nCreating indexes...")
        
        # Index on timestamp (descending) for sorting latest events
        events_collection.create_index(
            [('timestamp', DESCENDING)],
            name='timestamp_desc'
        )
        print("✅ Created index: timestamp_desc")
        
        # Compound index on request_id and action_type for duplicate detection
        events_collection.create_index(
            [('request_id', ASCENDING), ('action_type', ASCENDING)],
            name='request_id_action_type',
            unique=True  # Prevent duplicate events
        )
        print("✅ Created index: request_id_action_type (unique)")
        
        # Index on action_type for filtering by event type
        events_collection.create_index(
            [('action_type', ASCENDING)],
            name='action_type'
        )
        print("✅ Created index: action_type")
        
        # List all indexes
        print("\nCurrent indexes:")
        for index in events_collection.list_indexes():
            print(f"  - {index['name']}: {index.get('key', {})}")
        
        # Display collection stats
        stats = db.command('collstats', 'events')
        print(f"\nCollection stats:")
        print(f"  - Document count: {stats.get('count', 0)}")
        print(f"  - Storage size: {stats.get('storageSize', 0)} bytes")
        print(f"  - Total indexes: {stats.get('nindexes', 0)}")
        
        print("\n" + "="*60)
        print("✅ MongoDB setup completed successfully!")
        print("="*60)
        print("\nYou can now run the application:")
        print("  python run.py")
        print("\nOr test with sample data:")
        print("  python test_webhook.py")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error setting up MongoDB: {str(e)}")
        print("\nTroubleshooting:")
        print("1. Make sure MongoDB is installed:")
        print("   macOS: brew install mongodb-community")
        print("   Linux: sudo apt-get install mongodb")
        print("\n2. Make sure MongoDB is running:")
        print("   macOS: brew services start mongodb-community")
        print("   Linux: sudo systemctl start mongodb")
        print("\n3. Check if port 27017 is available:")
        print("   lsof -i :27017")
        
        return False

def clear_database():
    """
    Clear all events from the database (use with caution!)
    """
    try:
        client = MongoClient('mongodb://localhost:27017/', serverSelectionTimeoutMS=5000)
        db = client['github_webhooks']
        
        count = db.events.count_documents({})
        if count == 0:
            print("Database is already empty.")
            return
        
        response = input(f"⚠️  This will delete {count} events. Are you sure? (yes/no): ")
        if response.lower() == 'yes':
            result = db.events.delete_many({})
            print(f"✅ Deleted {result.deleted_count} events")
        else:
            print("Operation cancelled")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")

def show_stats():
    """
    Display database statistics
    """
    try:
        client = MongoClient('mongodb://localhost:27017/', serverSelectionTimeoutMS=5000)
        db = client['github_webhooks']
        
        # Count events by type
        pipeline = [
            {
                '$group': {
                    '_id': '$action_type',
                    'count': {'$sum': 1}
                }
            },
            {
                '$sort': {'count': -1}
            }
        ]
        
        print("\n" + "="*60)
        print("Database Statistics")
        print("="*60)
        
        total = db.events.count_documents({})
        print(f"\nTotal events: {total}")
        
        if total > 0:
            print("\nEvents by type:")
            for result in db.events.aggregate(pipeline):
                event_type = result['_id']
                count = result['count']
                print(f"  - {event_type}: {count}")
            
            # Get latest event
            latest = db.events.find_one(sort=[('timestamp', DESCENDING)])
            if latest:
                print(f"\nLatest event:")
                print(f"  - Type: {latest['action_type']}")
                print(f"  - Author: {latest['author']}")
                print(f"  - Time: {latest['timestamp']}")
        
        print("="*60)
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == 'clear':
            clear_database()
        elif command == 'stats':
            show_stats()
        else:
            print(f"Unknown command: {command}")
            print("\nAvailable commands:")
            print("  python setup_mongodb.py        - Set up database and indexes")
            print("  python setup_mongodb.py clear  - Clear all events")
            print("  python setup_mongodb.py stats  - Show database statistics")
    else:
        setup_mongodb()
