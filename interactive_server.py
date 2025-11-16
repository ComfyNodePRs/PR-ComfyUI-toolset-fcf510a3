"""
Interactive Problem Server for ComfyUI
Provides REST API and web interface for interactive node decisions
"""

from flask import Flask, request, jsonify, render_template_string
import uuid
import time
from datetime import datetime
import os
from pathlib import Path

app = Flask(__name__)

# In-memory storage for problems
problems = {}

# Configuration
SHARED_IMAGE_DIR = os.getenv('SHARED_IMAGE_DIR', '/tmp/comfyui_interactive')
Path(SHARED_IMAGE_DIR).mkdir(parents=True, exist_ok=True)

# HTML template for the web interface
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>ComfyUI Interactive Selector</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1400px;
            margin: 0 auto;
        }
        
        h1 {
            color: white;
            text-align: center;
            margin-bottom: 30px;
            font-size: 2.5em;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }
        
        .stats {
            background: rgba(255,255,255,0.95);
            padding: 15px;
            border-radius: 10px;
            margin-bottom: 30px;
            text-align: center;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        
        .stats span {
            display: inline-block;
            margin: 0 20px;
            font-size: 1.1em;
        }
        
        .pending-count {
            color: #e74c3c;
            font-weight: bold;
        }
        
        .solved-count {
            color: #27ae60;
            font-weight: bold;
        }
        
        .problem-card {
            background: white;
            border-radius: 15px;
            padding: 25px;
            margin-bottom: 30px;
            box-shadow: 0 8px 16px rgba(0,0,0,0.2);
            transition: transform 0.2s;
        }
        
        .problem-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 12px 24px rgba(0,0,0,0.3);
        }
        
        .problem-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 20px;
            padding-bottom: 15px;
            border-bottom: 2px solid #ecf0f1;
        }
        
        .problem-id {
            font-family: 'Courier New', monospace;
            background: #ecf0f1;
            padding: 8px 15px;
            border-radius: 5px;
            font-size: 0.9em;
        }
        
        .status-badge {
            padding: 8px 20px;
            border-radius: 20px;
            font-weight: bold;
            text-transform: uppercase;
            font-size: 0.85em;
        }
        
        .status-pending {
            background: #e74c3c;
            color: white;
        }
        
        .status-solved {
            background: #27ae60;
            color: white;
        }
        
        .timestamp {
            color: #7f8c8d;
            font-size: 0.9em;
            margin-top: 5px;
        }
        
        .image-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }
        
        .image-option {
            position: relative;
            border-radius: 10px;
            overflow: hidden;
            box-shadow: 0 4px 8px rgba(0,0,0,0.1);
            transition: all 0.3s;
        }
        
        .image-option:hover {
            transform: scale(1.05);
            box-shadow: 0 8px 16px rgba(0,0,0,0.2);
        }
        
        .image-option img {
            width: 100%;
            height: auto;
            display: block;
        }
        
        .image-option button {
            position: absolute;
            bottom: 0;
            left: 0;
            right: 0;
            background: rgba(52, 152, 219, 0.95);
            color: white;
            border: none;
            padding: 15px;
            font-size: 1.1em;
            font-weight: bold;
            cursor: pointer;
            transition: background 0.3s;
        }
        
        .image-option button:hover {
            background: rgba(41, 128, 185, 0.95);
        }
        
        .image-option button:active {
            background: rgba(30, 100, 150, 0.95);
        }
        
        .image-number {
            position: absolute;
            top: 10px;
            left: 10px;
            background: rgba(0,0,0,0.7);
            color: white;
            width: 40px;
            height: 40px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.2em;
            font-weight: bold;
        }
        
        .selected-answer {
            background: #27ae60;
            color: white;
            padding: 15px;
            border-radius: 10px;
            text-align: center;
            font-size: 1.2em;
            font-weight: bold;
            margin-top: 20px;
        }
        
        .no-problems {
            background: white;
            padding: 60px;
            border-radius: 15px;
            text-align: center;
            box-shadow: 0 8px 16px rgba(0,0,0,0.2);
        }
        
        .no-problems h2 {
            color: #7f8c8d;
            margin-bottom: 15px;
        }
        
        .no-problems p {
            color: #95a5a6;
            font-size: 1.1em;
        }
        
        .refresh-notice {
            background: rgba(255,255,255,0.95);
            padding: 10px;
            border-radius: 5px;
            text-align: center;
            margin-bottom: 20px;
            font-size: 0.9em;
            color: #7f8c8d;
        }
    </style>
    <script>
        function selectImage(problemId, index) {
            fetch(`/api/solve/${problemId}`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ answer: index })
            })
            .then(response => response.json())
            .then(data => {
                if (data.status === 'success') {
                    location.reload();
                }
            })
            .catch(error => console.error('Error:', error));
        }
        
        // Auto-refresh every 5 seconds
        setTimeout(() => location.reload(), 5000);
    </script>
</head>
<body>
    <div class="container">
        <h1>🎨 ComfyUI Interactive Selector</h1>
        
        <div class="refresh-notice">
            ⟳ Page auto-refreshes every 5 seconds
        </div>
        
        <div class="stats">
            <span>Total Problems: <strong>{{ total_problems }}</strong></span>
            <span class="pending-count">Pending: {{ pending_problems }}</span>
            <span class="solved-count">Solved: {{ solved_problems }}</span>
        </div>
        
        {% if problems|length == 0 %}
        <div class="no-problems">
            <h2>✨ No Active Problems</h2>
            <p>Waiting for ComfyUI workflows to submit interactive decisions...</p>
        </div>
        {% endif %}
        
        {% for problem_id, problem in problems.items() %}
        <div class="problem-card">
            <div class="problem-header">
                <div>
                    <div class="problem-id">ID: {{ problem_id[:8] }}...</div>
                    <div class="timestamp">{{ problem.timestamp }}</div>
                </div>
                <div class="status-badge status-{{ problem.status }}">
                    {{ problem.status }}
                </div>
            </div>
            
            {% if problem.status == 'pending' %}
            <h3 style="margin-bottom: 20px; color: #2c3e50;">Select your favorite image:</h3>
            <div class="image-grid">
                {% for idx, image_path in enumerate(problem.images) %}
                <div class="image-option">
                    <div class="image-number">{{ idx }}</div>
                    <img src="/images/{{ image_path }}" alt="Option {{ idx }}" onerror="this.src='data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 width=%22300%22 height=%22300%22><rect width=%22300%22 height=%22300%22 fill=%22%23ddd%22/><text x=%2250%25%22 y=%2250%25%22 text-anchor=%22middle%22 dy=%22.3em%22 fill=%22%23999%22>Image not found</text></svg>'">
                    <button onclick="selectImage('{{ problem_id }}', {{ idx }})">
                        Select Image {{ idx }}
                    </button>
                </div>
                {% endfor %}
            </div>
            {% else %}
            <div class="selected-answer">
                ✓ Selected: Image {{ problem.answer }}
            </div>
            {% endif %}
        </div>
        {% endfor %}
    </div>
</body>
</html>
"""


@app.route('/')
def index():
    """Display web interface with all problems"""
    pending = sum(1 for p in problems.values() if p['status'] == 'pending')
    solved = sum(1 for p in problems.values() if p['status'] == 'solved')
    
    return render_template_string(
        HTML_TEMPLATE,
        problems=problems,
        total_problems=len(problems),
        pending_problems=pending,
        solved_problems=solved,
        enumerate=enumerate
    )


@app.route('/images/<path:filename>')
def serve_image(filename):
    """Serve images from shared directory"""
    from flask import send_from_directory
    return send_from_directory(SHARED_IMAGE_DIR, filename)


@app.route('/api/problem', methods=['POST'])
def create_problem():
    """Create a new problem"""
    data = request.json
    
    problem_id = str(uuid.uuid4())
    problems[problem_id] = {
        'type': data.get('type', 'image_selection'),
        'images': data.get('images', []),
        'answer': None,
        'status': 'pending',
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    
    return jsonify({
        'status': 'success',
        'problem_id': problem_id
    })


@app.route('/api/problem/<problem_id>', methods=['GET'])
def get_problem(problem_id):
    """Get problem status and answer"""
    if problem_id not in problems:
        return jsonify({
            'status': 'error',
            'message': 'Problem not found'
        }), 404
    
    problem = problems[problem_id]
    return jsonify({
        'status': 'success',
        'problem': problem
    })


@app.route('/api/solve/<problem_id>', methods=['POST'])
def solve_problem(problem_id):
    """Submit answer to a problem"""
    if problem_id not in problems:
        return jsonify({
            'status': 'error',
            'message': 'Problem not found'
        }), 404
    
    data = request.json
    answer = data.get('answer')
    
    if answer is None:
        return jsonify({
            'status': 'error',
            'message': 'Answer required'
        }), 400
    
    problems[problem_id]['answer'] = answer
    problems[problem_id]['status'] = 'solved'
    
    return jsonify({
        'status': 'success',
        'problem_id': problem_id,
        'answer': answer
    })


@app.route('/api/problems', methods=['GET'])
def list_problems():
    """List all problems"""
    return jsonify({
        'status': 'success',
        'problems': problems
    })


@app.route('/api/cleanup', methods=['POST'])
def cleanup_solved():
    """Remove solved problems"""
    global problems
    problems = {k: v for k, v in problems.items() if v['status'] == 'pending'}
    
    return jsonify({
        'status': 'success',
        'remaining': len(problems)
    })


if __name__ == '__main__':
    print(f"Starting Interactive Server...")
    print(f"Shared image directory: {SHARED_IMAGE_DIR}")
    print(f"Web interface: http://localhost:5000")
    print(f"API endpoint: http://localhost:5000/api/problem")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
