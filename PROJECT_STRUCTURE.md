# 📦 Project Structure

ComfyUI Interactive Selector - Complete Package

## 📁 File Organization

```
comfyui-interactive/
├── 🌐 Server Files
│   ├── interactive_server.py      # Flask server with API + web UI
│   ├── requirements.txt           # Python dependencies
│   └── config.env                 # Configuration template
│
├── 🔧 ComfyUI Integration
│   ├── interactive_nodes.py       # Custom nodes for ComfyUI
│   └── __init__.py               # Node package initialization
│
├── 🧪 Testing & Setup
│   ├── test_interactive.py        # API and workflow tests
│   └── install.sh                # Automated installation script
│
└── 📚 Documentation
    ├── README.md                  # Complete documentation
    ├── QUICKSTART.md              # 5-minute setup guide
    └── EXAMPLES.md                # 15+ workflow examples
```

## 🔄 Data Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                        COMFYUI WORKFLOW                          │
│                                                                   │
│  [Generate Images] → [Interactive Image Selector Node]          │
│                              ↓                                   │
│                    1. Save images to shared dir                 │
│                    2. POST /api/problem                         │
│                    3. Poll GET /api/problem/{id}                │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                        FLASK SERVER                              │
│                                                                   │
│  • Receives problem via API                                      │
│  • Stores in memory                                              │
│  • Serves web interface                                          │
│  • Returns answer when available                                 │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                        WEB BROWSER                               │
│                                                                   │
│  • User views images at http://localhost:5000                   │
│  • Clicks favorite image                                         │
│  • POST /api/solve/{id} with answer                             │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                        COMFYUI NODE                              │
│                                                                   │
│  • Receives answer from polling                                  │
│  • Returns selected image to workflow                            │
│  • Continues execution                                           │
└─────────────────────────────────────────────────────────────────┘
```

## 🗂️ Shared Storage

```
/tmp/comfyui_interactive/  (or custom path)
├── batch_abc123_image_0.png
├── batch_abc123_image_1.png
├── batch_abc123_image_2.png
└── batch_abc123_image_3.png
```

Both ComfyUI and Flask must have access to this directory.

## 🔌 API Endpoints

### Flask Server API

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/problem` | Submit new problem |
| GET | `/api/problem/{id}` | Check problem status |
| POST | `/api/solve/{id}` | Submit answer |
| GET | `/api/problems` | List all problems |
| POST | `/api/cleanup` | Remove solved problems |
| GET | `/images/{filename}` | Serve image files |
| GET | `/` | Web interface |

## 🎯 Node Inputs/Outputs

### InteractiveImageSelector

```python
INPUT:
  - images: IMAGE (batch)
  - timeout: INT (optional)

OUTPUT:
  - selected_image: IMAGE
  - selected_index: INT
```

### InteractiveLatentSelector

```python
INPUT:
  - latents: LATENT (batch)
  - vae: VAE
  - timeout: INT (optional)

OUTPUT:
  - selected_latent: LATENT
  - selected_index: INT
```

## ⚙️ Configuration

### Environment Variables

```bash
# Server URL
INTERACTIVE_SERVER_URL=http://localhost:5000

# Shared directory (MUST match on both sides)
SHARED_IMAGE_DIR=/tmp/comfyui_interactive
```

### Node Parameters

```python
# In interactive_nodes.py
self.poll_interval = 2      # Check server every N seconds
self.timeout = 300          # Default timeout (5 minutes)
```

### Server Settings

```python
# In interactive_server.py
app.run(
    host='0.0.0.0',         # Listen on all interfaces
    port=5000,              # Server port
    debug=True              # Debug mode
)
```

## 🚀 Deployment Options

### Local Development
```bash
# Terminal 1
python interactive_server.py

# Terminal 2
cd ComfyUI && python main.py
```

### Production
- Use Gunicorn for Flask
- Nginx as reverse proxy
- Systemd service for auto-start
- Docker container (future)

### Remote Server
- Set INTERACTIVE_SERVER_URL to remote IP
- Ensure firewall allows port 5000
- Use HTTPS for production

## 📊 Memory Usage

- **Flask Server**: ~50MB base + ~1MB per pending problem
- **ComfyUI Node**: Minimal overhead (just polling)
- **Images**: Stored on disk, not in memory

## 🔐 Security Notes

**Current Implementation** (Development):
- No authentication
- No HTTPS
- No rate limiting
- Local network only

**Production Recommendations**:
- Add API authentication
- Use HTTPS with SSL
- Implement rate limiting
- Add CORS if needed
- Sanitize file paths

## 🧹 Cleanup

### Manual Cleanup
```bash
# Remove old images
rm -rf /tmp/comfyui_interactive/*

# Clear solved problems (via API)
curl -X POST http://localhost:5000/api/cleanup
```

### Automatic Cleanup (Future)
- Time-based: Remove problems older than X hours
- Count-based: Keep only N most recent problems
- On-demand: Cleanup button in web UI

## 📈 Scaling Considerations

**Current Limits**:
- Single Flask process (development)
- In-memory storage
- No persistence

**To Scale**:
- Use Redis for problem storage
- Multiple Flask workers (Gunicorn)
- WebSocket for real-time updates
- Database for history/analytics
- Message queue for high traffic

## 🔍 Debugging

### Check Server Status
```bash
curl http://localhost:5000/api/problems
```

### Test Image Access
```bash
ls -la /tmp/comfyui_interactive/
```

### Monitor Logs
```bash
# Flask logs in terminal
python interactive_server.py

# ComfyUI logs in console
# Look for "Waiting for user selection..."
```

### Network Issues
```bash
# Test server is reachable
curl http://localhost:5000

# Check firewall
sudo ufw status
```

## 🎓 Learning Path

1. **Beginner**: Run test_interactive.py
2. **Intermediate**: Create simple workflows
3. **Advanced**: Multi-stage selection
4. **Expert**: Custom node modifications

## 📦 Package Contents Summary

| File | Size | Purpose |
|------|------|---------|
| interactive_server.py | 12KB | Core server implementation |
| interactive_nodes.py | 8KB | ComfyUI custom nodes |
| README.md | 7KB | Full documentation |
| EXAMPLES.md | 7KB | Workflow examples |
| QUICKSTART.md | 3KB | Quick setup guide |
| test_interactive.py | 5KB | Testing utilities |
| install.sh | 3KB | Installation script |
| requirements.txt | <1KB | Dependencies |
| config.env | <1KB | Configuration template |
| __init__.py | <1KB | Package init |

**Total Package**: ~60KB (excluding dependencies)

## 🎉 Next Steps

1. Read QUICKSTART.md
2. Run install.sh
3. Test with test_interactive.py
4. Try examples from EXAMPLES.md
5. Build your own workflows!

---

**Questions?** See README.md for detailed help.
