from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

todos = []

@app.route('/todos', methods=['GET'])
def get_todos():
    return jsonify(todos)

@app.route('/todos', methods=['POST'])
def add_todo():
    data = request.get_json()

    todo = {
        "task": data["task"]
    }

    todos.append(todo)

    return jsonify(todo), 201

@app.route('/todos/<int:index>', methods=['DELETE'])
def delete_todo(index):
    if index < len(todos):
        todos.pop(index)
        return jsonify({"message": "Task deleted!"})

    return jsonify({"error": "Invalid index"}), 404

@app.route('/')
def home():
    return "Flask is working!"

if __name__ == '__main__':
    app.run(debug=True)
