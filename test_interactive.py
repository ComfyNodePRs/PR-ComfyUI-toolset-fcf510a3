"""
Test script to demonstrate the Interactive Server API
Run this alongside the Flask server to test the workflow
"""

import requests
import time
from pathlib import Path

# Configuration
SERVER_URL = "http://localhost:5000"
SHARED_DIR = Path("/tmp/comfyui_interactive")


def create_test_images():
    """Create some test images"""
    from PIL import Image, ImageDraw, ImageFont
    
    SHARED_DIR.mkdir(parents=True, exist_ok=True)
    image_paths = []
    
    colors = ["red", "blue", "green", "yellow"]
    
    for i, color in enumerate(colors):
        # Create a simple colored image with text
        img = Image.new('RGB', (512, 512), color=color)
        draw = ImageDraw.Draw(img)
        
        # Add text
        text = f"Image {i}\n{color.upper()}"
        # Use default font
        draw.text((256, 256), text, fill="white", anchor="mm")
        
        # Save
        filename = f"test_image_{i}.png"
        filepath = SHARED_DIR / filename
        img.save(filepath)
        image_paths.append(filename)
        print(f"Created: {filepath}")
    
    return image_paths


def test_workflow():
    """Simulate the ComfyUI workflow"""
    print("\n" + "="*60)
    print("Testing Interactive Server Workflow")
    print("="*60 + "\n")
    
    # Step 1: Create test images
    print("Step 1: Creating test images...")
    image_paths = create_test_images()
    print(f"✓ Created {len(image_paths)} images\n")
    
    # Step 2: Submit problem
    print("Step 2: Submitting problem to server...")
    response = requests.post(
        f"{SERVER_URL}/api/problem",
        json={
            "type": "image_selection",
            "images": image_paths
        }
    )
    
    if response.status_code != 200:
        print(f"✗ Failed to submit problem: {response.text}")
        return
    
    data = response.json()
    problem_id = data['problem_id']
    print(f"✓ Problem created: {problem_id}\n")
    
    # Step 3: Show instructions
    print("Step 3: Waiting for user selection...")
    print(f"👉 Open browser: {SERVER_URL}")
    print(f"👉 Select your favorite image")
    print(f"👉 Problem ID: {problem_id}\n")
    
    # Step 4: Poll for answer
    print("Step 4: Polling for answer...")
    start_time = time.time()
    timeout = 300  # 5 minutes
    
    while time.time() - start_time < timeout:
        response = requests.get(f"{SERVER_URL}/api/problem/{problem_id}")
        
        if response.status_code == 200:
            data = response.json()
            problem = data['problem']
            
            if problem['status'] == 'solved':
                answer = problem['answer']
                print(f"\n✓ User selected: Image {answer}")
                print(f"✓ Selected file: {image_paths[answer]}")
                print(f"✓ Total time: {int(time.time() - start_time)} seconds\n")
                return answer
        
        elapsed = int(time.time() - start_time)
        print(f"⏳ Waiting... ({elapsed}s elapsed)", end='\r')
        time.sleep(2)
    
    print("\n✗ Timeout - no answer received\n")
    return None


def test_api_endpoints():
    """Test all API endpoints"""
    print("\n" + "="*60)
    print("Testing API Endpoints")
    print("="*60 + "\n")
    
    # Create a problem
    print("Testing POST /api/problem...")
    response = requests.post(
        f"{SERVER_URL}/api/problem",
        json={
            "type": "image_selection",
            "images": ["test1.png", "test2.png"]
        }
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}\n")
    problem_id = response.json()['problem_id']
    
    # Get problem
    print("Testing GET /api/problem/{id}...")
    response = requests.get(f"{SERVER_URL}/api/problem/{problem_id}")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}\n")
    
    # Solve problem
    print("Testing POST /api/solve/{id}...")
    response = requests.post(
        f"{SERVER_URL}/api/solve/{problem_id}",
        json={"answer": 1}
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}\n")
    
    # List problems
    print("Testing GET /api/problems...")
    response = requests.get(f"{SERVER_URL}/api/problems")
    print(f"Status: {response.status_code}")
    print(f"Total problems: {len(response.json()['problems'])}\n")
    
    # Cleanup
    print("Testing POST /api/cleanup...")
    response = requests.post(f"{SERVER_URL}/api/cleanup")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}\n")


if __name__ == "__main__":
    import sys
    
    print("\n🧪 Interactive Server Test Suite\n")
    
    # Check if server is running
    try:
        response = requests.get(SERVER_URL, timeout=2)
        print(f"✓ Server is running at {SERVER_URL}\n")
    except:
        print(f"✗ Server is not running at {SERVER_URL}")
        print(f"Please start server: python interactive_server.py\n")
        sys.exit(1)
    
    # Run tests
    if len(sys.argv) > 1 and sys.argv[1] == "--api":
        test_api_endpoints()
    else:
        test_workflow()
    
    print("="*60)
    print("Test complete!")
    print("="*60 + "\n")
