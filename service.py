from flask import Flask, render_template, request, redirect
from pymongo import MongoClient
from bson.objectid import ObjectId
from datetime import datetime

app = Flask(__name__)

# ---------- DATABASE ----------
client = MongoClient("mongodb://localhost:27017/")
db = client.issue_management_db
collection = db.issues

# ---------- SHOW FORM ----------
@app.route('/')
def show_form():
    return render_template('form1.html')

# ---------- SUBMIT FORM ----------
@app.route('/submit', methods=['POST'])
def submit_form():
    issue_type = request.form['issue']

    # Business Rule: Auto description
    if issue_type == "Software":
        description = "Application not responding"
        priority = "Medium"
    elif issue_type == "Hardware":
        description = request.form['description']
        priority = "High"
    else:
        description = request.form['description']
        priority = "Low"

    record = {
        "name": request.form['name'],
        "issue": issue_type,
        "description": description,
        "priority": priority,
        "status": "Open",
        "created_at": datetime.now()
    }

    collection.insert_one(record)
    return redirect('/records')

# ---------- SHOW RECORDS ----------
@app.route('/records')
def show_records():
    data = list(collection.find())
    return render_template('records.html', records=data)

# ---------- MOVE TO IN PROGRESS ----------
@app.route('/progress/<id>')
def progress_issue(id):
    collection.update_one(
        {"_id": ObjectId(id)},
        {"$set": {"status": "In Progress"}}
    )
    return redirect('/records')

# ---------- CLOSE ISSUE ----------
@app.route('/close/<id>')
def close_issue(id):
    collection.update_one(
        {"_id": ObjectId(id)},
        {"$set": {"status": "Closed"}}
    )
    return redirect('/records')

# ---------- DELETE ISSUE ----------
@app.route('/delete/<id>')
def delete_issue(id):
    collection.delete_one({"_id": ObjectId(id)})
    return redirect('/records')

# ---------- RUN ----------
if __name__ == '__main__':
    app.run(debug=True, port=5001)
