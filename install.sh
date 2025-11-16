#!/bin/bash

# Installation script for ComfyUI Interactive Selector
# This script helps set up the Flask server and ComfyUI node

set -e

echo "======================================"
echo "ComfyUI Interactive Selector Setup"
echo "======================================"
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 1. Check Python
echo -e "${YELLOW}Step 1: Checking Python...${NC}"
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo "✓ Found: $PYTHON_VERSION"
else
    echo "✗ Python 3 not found. Please install Python 3.8+"
    exit 1
fi
echo ""

# 2. Install Flask dependencies
echo -e "${YELLOW}Step 2: Installing Flask dependencies...${NC}"
if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt
    echo -e "${GREEN}✓ Dependencies installed${NC}"
else
    echo "✗ requirements.txt not found"
    exit 1
fi
echo ""

# 3. Create shared directory
echo -e "${YELLOW}Step 3: Creating shared directory...${NC}"
SHARED_DIR="${SHARED_IMAGE_DIR:-/tmp/comfyui_interactive}"
mkdir -p "$SHARED_DIR"
echo -e "${GREEN}✓ Created: $SHARED_DIR${NC}"
echo ""

# 4. Find ComfyUI installation
echo -e "${YELLOW}Step 4: Looking for ComfyUI installation...${NC}"
if [ -z "$COMFYUI_PATH" ]; then
    echo "COMFYUI_PATH not set. Please specify your ComfyUI directory:"
    read -p "ComfyUI path (or press Enter to skip): " COMFYUI_PATH
fi

if [ -n "$COMFYUI_PATH" ] && [ -d "$COMFYUI_PATH" ]; then
    CUSTOM_NODES_DIR="$COMFYUI_PATH/custom_nodes/comfyui-interactive"
    
    echo "Installing nodes to: $CUSTOM_NODES_DIR"
    mkdir -p "$CUSTOM_NODES_DIR"
    
    # Copy node files
    cp interactive_nodes.py "$CUSTOM_NODES_DIR/"
    cp __init__.py "$CUSTOM_NODES_DIR/"
    
    echo -e "${GREEN}✓ Nodes installed to ComfyUI${NC}"
    echo "  Please restart ComfyUI to load the new nodes"
else
    echo "⚠ ComfyUI path not found or not specified"
    echo "  You can manually copy files later:"
    echo "  1. Copy interactive_nodes.py to ComfyUI/custom_nodes/"
    echo "  2. Copy __init__.py to ComfyUI/custom_nodes/"
fi
echo ""

# 5. Environment setup
echo -e "${YELLOW}Step 5: Environment configuration...${NC}"
if [ ! -f ".env" ]; then
    cp config.env .env
    echo -e "${GREEN}✓ Created .env file${NC}"
    echo "  Edit .env to customize configuration"
else
    echo "⚠ .env already exists, not overwriting"
fi
echo ""

# 6. Test server
echo -e "${YELLOW}Step 6: Testing Flask server...${NC}"
echo "Starting server in test mode..."
timeout 3 python3 interactive_server.py &> /dev/null && \
    echo -e "${GREEN}✓ Server starts successfully${NC}" || \
    echo "⚠ Could not start server (this is OK for setup)"
echo ""

# Summary
echo "======================================"
echo "Installation Complete!"
echo "======================================"
echo ""
echo "Next steps:"
echo "1. Start Flask server:"
echo "   $ python interactive_server.py"
echo ""
echo "2. Open browser:"
echo "   http://localhost:5000"
echo ""
echo "3. Restart ComfyUI"
echo ""
echo "4. Add 'Interactive Image Selector' node to workflow"
echo ""
echo "5. Run test (optional):"
echo "   $ python test_interactive.py"
echo ""
echo "Documentation: README.md"
echo "======================================"
