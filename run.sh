#!/bin/bash
# AI Website Builder Pro — Launch Script (100% Free, No API Key)
set -e

cd "$(dirname "$0")"

echo ""
echo "══════════════════════════════════════════"
echo "   🌐  AI Website Builder Pro"
echo "   100% Free — Powered by Ollama"
echo "══════════════════════════════════════════"
echo ""

# Install dependencies
echo "→ Installing dependencies…"
pip3 install streamlit requests --quiet

# Check Ollama
if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo ""
    echo "⚠️  Ollama is not running! Start it with:"
    echo "   ollama serve"
    echo ""
    echo "   (in a separate terminal window)"
    echo ""
    read -p "Press Enter once Ollama is running…"
fi

# Show available models
echo ""
echo "→ Available models:"
ollama list 2>/dev/null || echo "  (run: ollama list)"
echo ""
echo "→ Tip: For best results run: ollama pull qwen2.5-coder:7b"
echo ""
echo "→ Starting app…"
echo "   Open: http://localhost:8501"
echo "   LAN:  http://$(ipconfig getifaddr en0 2>/dev/null || hostname -I 2>/dev/null | awk '{print $1}'):8501"
echo ""

python3 -m streamlit run app.py \
    --server.port 8501 \
    --server.address 0.0.0.0 \
    --server.headless true \
    --browser.gatherUsageStats false
