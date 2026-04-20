# 🌐 AI Website Builder Pro

> Build any website from a chat prompt — **100% free, no API key, runs locally.**

Powered by [Ollama](https://ollama.com) — the AI runs on your own machine.  
Built with [Streamlit](https://streamlit.io).

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.35+-red)
![Ollama](https://img.shields.io/badge/Ollama-Local%20AI-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## Features

- **💬 Chat to build** — describe any website in plain English, it builds it instantly
- **♾️ Unlimited projects** — create as many websites as you want, all saved locally
- **🔄 Continue editing** — every project remembers the full conversation history
- **🧠 Self-learning** — auto-updates its knowledge base every 6 hours with new CSS/JS techniques
- **🎸 Guitar connection** — plug in your guitar, it analyzes the sound and inspires the design
- **🚀 Go live on LAN** — one click to serve any website on your home network
- **📱 Responsive preview** — desktop / laptop / mobile view built in
- **⬇️ Export** — download as single HTML file or ZIP with chat history

---

## Quick Start

### 1. Install Ollama
Download from [ollama.com](https://ollama.com) then run:
```bash
ollama serve
```

### 2. Pull a model (recommended for best websites)
```bash
ollama pull qwen2.5-coder:7b
```

### 3. Clone & run this app
```bash
git clone https://github.com/Jboy-dev/ai-website-builder
cd ai-website-builder
bash run.sh
```

Then open **http://localhost:8501** in your browser.

---

## Manual Install

```bash
pip install streamlit requests
python -m streamlit run app.py
```

Optional guitar/audio support:
```bash
pip install sounddevice numpy
```

---

## How It Works

1. Create a new project in the sidebar
2. Type what you want: *"Make a dark portfolio site with animated particles and a contact form"*
3. The AI generates the full HTML/CSS/JS — displayed as a live preview instantly
4. Keep chatting to refine it: *"Change the colors to purple and add a testimonials section"*
5. Download or serve it live on your network

---

## Best Models for Website Building

| Model | Quality | Speed | Size |
|-------|---------|-------|------|
| `qwen2.5-coder:7b` | ⭐⭐⭐⭐⭐ | Fast | 4.7 GB |
| `qwen2.5-coder:3b` | ⭐⭐⭐⭐ | Very fast | 2.0 GB |
| `codellama:7b` | ⭐⭐⭐⭐ | Fast | 3.8 GB |
| `llama3.2` | ⭐⭐⭐ | Fast | 2.0 GB |
| `deepseek-r1:latest` | ⭐⭐⭐⭐ | Medium | 4.7 GB |

---

## Project Structure

```
ai-website-builder/
├── app.py              # Main Streamlit app
├── requirements.txt    # Python dependencies
├── run.sh             # One-click launch script
├── .gitignore
└── README.md
```

User data (projects, knowledge base) is stored locally and never tracked by git.

---

## License

MIT — free to use, modify, and share.

---

Made by [Jboy-dev](https://github.com/Jboy-dev)
