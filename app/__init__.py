from flask import Flask
from flask_cors import CORS

from app.webhook.routes import webhook
from app.extensions import mongo


# Creating our flask app
def create_app():

    app = Flask(__name__)
    
    # MongoDB configuration
    app.config["MONGO_URI"] = "mongodb://localhost:27017/github_webhooks"
    
    # Initialize extensions
    mongo.init_app(app)
    CORS(app)
    
    # registering all the blueprints
    app.register_blueprint(webhook)
    
    return app
