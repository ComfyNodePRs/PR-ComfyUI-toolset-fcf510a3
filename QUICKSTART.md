# Quick Start Guide

Get up and running in 5 minutes!

## 🚀 Installation

### Option A: Automatic Install

```bash
chmod +x install.sh
./install.sh
```

### Option B: Manual Install

1. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Copy ComfyUI node:**
   ```bash
   cp interactive_nodes.py /path/to/ComfyUI/custom_nodes/
   cp __init__.py /path/to/ComfyUI/custom_nodes/
   ```

3. **Create shared directory:**
   ```bash
   mkdir -p /tmp/comfyui_interactive
   ```

## 🎬 First Run

### Terminal 1: Start Flask Server
```bash
python interactive_server.py
```

You should see:
```
Starting Interactive Server...
Shared image directory: /tmp/comfyui_interactive
Web interface: http://localhost:5000
API endpoint: http://localhost:5000/api/problem
```

### Terminal 2: Start ComfyUI
```bash
cd /path/to/ComfyUI
python main.py
```

### Browser: Open Web Interface
Navigate to: `http://localhost:5000`

## 📝 Create Your First Interactive Workflow

### Simple Example

1. In ComfyUI, create this workflow:

```
[Load Image] ──> [Batch Images] ──> [Interactive Image Selector] ──> [Preview Image]
[Load Image] ─┘
[Load Image] ─┘
[Load Image] ─┘
```

2. Run the workflow

3. ComfyUI will pause and print:
```
⏳ Waiting for user selection...
🌐 Open browser: http://localhost:5000
🆔 Problem ID: abc123...
```

4. Go to browser, you'll see your 4 images

5. Click on your favorite

6. Workflow continues automatically!

### Advanced Example: Generate and Select

```
[Empty Latent] ──> [KSampler] ──┬──> [Interactive Latent Selector] ──> [VAE Decode] ──> [Save]
[CLIP]         ─┘               │                    ↑
[Model]        ─┘               │                    │
[VAE]          ─────────────────┘                    │
[Positive]     ─────────────────────────────────────┘
```

This generates multiple variations and lets you pick the best one!

## 🧪 Test It

Run the test script to verify everything works:

```bash
python test_interactive.py
```

This will:
1. Create 4 colored test images
2. Submit them to the server
3. Wait for you to select one
4. Show the result

## 🔧 Common Issues

### "Connection refused"
- Make sure Flask server is running
- Check URL: `http://localhost:5000`

### "Images not found"
- Verify both ComfyUI and Flask use same `SHARED_IMAGE_DIR`
- Check directory permissions

### "Node not found in ComfyUI"
- Restart ComfyUI after copying files
- Check file is in `custom_nodes/` directory

## 🎓 Next Steps

1. Read the full [README.md](README.md) for detailed documentation
2. Check [API Reference](README.md#-api-reference) for custom integrations
3. Explore example workflows
4. Customize the web interface

## 💡 Tips

- **Multiple Problems**: Server can handle multiple pending selections
- **Timeout**: Default is 5 minutes, adjust in node settings
- **Auto-refresh**: Web page refreshes every 5 seconds
- **Cleanup**: Use `/api/cleanup` to remove old solved problems

## 🎉 You're Ready!

Start creating interactive workflows and enjoy human-in-the-loop AI generation!

---

**Need help?** Check the main README or create an issue.
