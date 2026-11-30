import os
import json
from urllib.parse import quote_plus
from flask import Flask, jsonify, render_template, request, redirect, url_for
from pymongo import MongoClient
from pymongo.errors import PyMongoError

if os.path.exists(".env"):
    with open(".env") as f:
        for line in f:
            if "=" in line and not line.startswith("#"):
                key, val = line.strip().split("=", 1)
                os.environ[key] = val

app = Flask(__name__)

# Load credentials safely from environment variables
username = quote_plus(os.environ.get("MONGO_USER", ""))
password = quote_plus(os.environ.get("MONGO_PASS", ""))
cluster = os.environ.get("MONGO_CLUSTER", "")
MONGO_URI = f"mongodb+srv://{username}:{password}@{cluster}/?retryWrites=true&w=majority"
collection = None
try:
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
    db = client["flask_app_db"]
    collection = db["submissions"]
except Exception as e:
    print(f"Initial MongoDB connection setup failed: {e}")


# Task 1: JSON API Route
@app.route("/api", methods=["GET"])
def get_api_data():
    try:
        file_path = os.path.join(app.root_path, "data.json")
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)
        return jsonify(data), 200
    except FileNotFoundError:
        return jsonify({"error": "Backend data file not found."}), 404
    except json.JSONDecodeError:
        return jsonify({"error": "Invalid JSON format in backend file."}), 500


# Task 2: Frontend Form & MongoDB Insertion
@app.route("/", methods=["GET", "POST"])
def index():
    error_message = None

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        message = request.form.get("message", "").strip()

        if not name or not email:
            error_message = "Name and Email are required fields."
            return render_template("index.html", error=error_message)

        document = {
            "name": name,
            "email": email,
            "message": message
        }

        try:
            collection.insert_one(document)
            return redirect(url_for("success"))
        except PyMongoError as e:
            error_message = f"Database error: {str(e)}"
        except Exception as e:
            error_message = f"An unexpected error occurred: {str(e)}"

    return render_template("index.html", error=error_message)


@app.route("/success", methods=["GET"])
def success():
    return render_template("success.html")

@app.route("/submittodoitem", methods=["POST"])
def submit_todo_item():
    item_name = request.form.get("itemName")
    item_description = request.form.get("itemDescription")
    if collection is not None:
        collection.insert_one({
            "itemName": item_name,
            "itemDescription": item_description
        })
    return "To-Do item submitted successfully!", 201
if __name__ == "__main__":
    app.run(debug=True)
    
