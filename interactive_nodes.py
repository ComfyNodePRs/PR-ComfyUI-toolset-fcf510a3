"""
ComfyUI Interactive Image Selector Node
Connects to Flask server for human-in-the-loop image selection
"""

import torch
import numpy as np
from PIL import Image
import requests
import time
import os
from pathlib import Path
import uuid


class InteractiveImageSelector:
    """
    Node that allows human to select their favorite image from a batch.
    Submits images to Flask server and waits for user selection.
    """
    
    def __init__(self):
        self.server_url = os.getenv('INTERACTIVE_SERVER_URL', 'http://localhost:5000')
        self.shared_dir = os.getenv('SHARED_IMAGE_DIR', '/tmp/comfyui_interactive')
        Path(self.shared_dir).mkdir(parents=True, exist_ok=True)
        self.poll_interval = 2  # seconds
        self.timeout = 300  # 5 minutes
    
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "images": ("IMAGE",),  # Batch of images
            },
            "optional": {
                "timeout": ("INT", {
                    "default": 300,
                    "min": 10,
                    "max": 3600,
                    "step": 10,
                    "display": "number"
                }),
            }
        }
    
    RETURN_TYPES = ("IMAGE", "INT")
    RETURN_NAMES = ("selected_image", "selected_index")
    FUNCTION = "select_image"
    CATEGORY = "interactive"
    OUTPUT_NODE = True
    
    def tensor_to_pil(self, image_tensor):
        """Convert ComfyUI image tensor to PIL Image"""
        # ComfyUI images are [H, W, C] in range [0, 1]
        image_np = (image_tensor.cpu().numpy() * 255).astype(np.uint8)
        return Image.fromarray(image_np)
    
    def save_images_to_shared_dir(self, images):
        """Save batch of images to shared directory and return relative paths"""
        batch_id = str(uuid.uuid4())[:8]
        image_paths = []
        
        for idx in range(images.shape[0]):
            image_tensor = images[idx]
            pil_image = self.tensor_to_pil(image_tensor)
            
            filename = f"{batch_id}_image_{idx}.png"
            filepath = os.path.join(self.shared_dir, filename)
            pil_image.save(filepath)
            
            image_paths.append(filename)
            print(f"Saved image {idx} to {filepath}")
        
        return image_paths
    
    def submit_problem(self, image_paths):
        """Submit problem to Flask server"""
        try:
            response = requests.post(
                f"{self.server_url}/api/problem",
                json={
                    "type": "image_selection",
                    "images": image_paths
                },
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            return data['problem_id']
        except Exception as e:
            raise RuntimeError(f"Failed to submit problem to server: {e}")
    
    def poll_for_answer(self, problem_id, timeout):
        """Poll server until problem is solved or timeout"""
        start_time = time.time()
        
        print(f"\n{'='*60}")
        print(f"⏳ Waiting for user selection...")
        print(f"🌐 Open browser: {self.server_url}")
        print(f"🆔 Problem ID: {problem_id}")
        print(f"{'='*60}\n")
        
        while time.time() - start_time < timeout:
            try:
                response = requests.get(
                    f"{self.server_url}/api/problem/{problem_id}",
                    timeout=5
                )
                response.raise_for_status()
                data = response.json()
                
                if data['status'] == 'success':
                    problem = data['problem']
                    
                    if problem['status'] == 'solved':
                        answer = problem['answer']
                        print(f"\n✓ User selected image {answer}!\n")
                        return answer
                
                # Still pending, wait and try again
                elapsed = int(time.time() - start_time)
                remaining = timeout - elapsed
                print(f"⏳ Waiting... ({elapsed}s elapsed, {remaining}s remaining)", end='\r')
                time.sleep(self.poll_interval)
                
            except Exception as e:
                print(f"\n⚠ Error polling server: {e}")
                time.sleep(self.poll_interval)
        
        raise TimeoutError(
            f"No answer received within {timeout} seconds. "
            f"Please check {self.server_url}"
        )
    
    def select_image(self, images, timeout=None):
        """Main function: save images, submit problem, wait for answer"""
        if timeout is None:
            timeout = self.timeout
        
        batch_size = images.shape[0]
        print(f"\n📸 Processing batch of {batch_size} images")
        
        # Validate batch size
        if batch_size < 2:
            raise ValueError("Need at least 2 images to choose from!")
        
        # Save images to shared directory
        image_paths = self.save_images_to_shared_dir(images)
        
        # Submit problem to server
        problem_id = self.submit_problem(image_paths)
        
        # Poll for answer
        selected_index = self.poll_for_answer(problem_id, timeout)
        
        # Validate index
        if not isinstance(selected_index, int) or selected_index < 0 or selected_index >= batch_size:
            raise ValueError(f"Invalid selection: {selected_index}")
        
        # Return selected image
        selected_image = images[selected_index:selected_index+1]
        
        return (selected_image, selected_index)


class InteractiveLatentSelector:
    """
    Similar to InteractiveImageSelector but works with latents.
    Decodes latents to images for display, then returns selected latent.
    """
    
    def __init__(self):
        self.server_url = os.getenv('INTERACTIVE_SERVER_URL', 'http://localhost:5000')
        self.shared_dir = os.getenv('SHARED_IMAGE_DIR', '/tmp/comfyui_interactive')
        Path(self.shared_dir).mkdir(parents=True, exist_ok=True)
        self.poll_interval = 2
        self.timeout = 300
    
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "latents": ("LATENT",),
                "vae": ("VAE",),
            },
            "optional": {
                "timeout": ("INT", {
                    "default": 300,
                    "min": 10,
                    "max": 3600,
                    "step": 10
                }),
            }
        }
    
    RETURN_TYPES = ("LATENT", "INT")
    RETURN_NAMES = ("selected_latent", "selected_index")
    FUNCTION = "select_latent"
    CATEGORY = "interactive"
    OUTPUT_NODE = True
    
    def select_latent(self, latents, vae, timeout=None):
        """Decode latents, let user select, return selected latent"""
        if timeout is None:
            timeout = self.timeout
        
        # Decode latents to images for preview
        latent_samples = latents["samples"]
        decoded_images = vae.decode(latent_samples)
        
        # Use the image selector to get user choice
        selector = InteractiveImageSelector()
        selector.server_url = self.server_url
        selector.shared_dir = self.shared_dir
        selector.timeout = timeout
        
        _, selected_index = selector.select_image(decoded_images, timeout)
        
        # Return the selected latent
        selected_latent = {
            "samples": latent_samples[selected_index:selected_index+1]
        }
        
        return (selected_latent, selected_index)


# Node registration
NODE_CLASS_MAPPINGS = {
    "InteractiveImageSelector": InteractiveImageSelector,
    "InteractiveLatentSelector": InteractiveLatentSelector,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "InteractiveImageSelector": "Interactive Image Selector 🎯",
    "InteractiveLatentSelector": "Interactive Latent Selector 🎯",
}
