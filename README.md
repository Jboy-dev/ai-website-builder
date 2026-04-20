# 🌐 AI Website Builder Pro

> Build any website from a chat prompt — **always online, 100% free.**

[![Deploy to Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://share.streamlit.io/deploy?repository=Jboy-dev/ai-website-builder)

**Always online** via Streamlit Community Cloud + Groq free API.  
**Offline mode** via Ollama — runs on your own machine with no internet.

---

## Live Demo

🚀 **[jboy-dev-ai-website-builder.streamlit.app](https://jboy-dev-ai-website-builder.streamlit.app)** *(deploy once to activate)*

---

## Features

- **💬 Chat to build** — describe any website, it builds it instantly
- **♾️ Unlimited projects** — all saved, never deleted
- **🔄 Continue editing** — full conversation history per project
- **🧠 Self-learning** — auto-updates with new CSS/JS techniques every 6h
- **🎸 Guitar connection** — sound analysis inspires the design palette
- **🚀 Go live on LAN** — one click to serve on your home network
- **📱 Responsive preview** — desktop / laptop / mobile views
- **⬇️ Export** — HTML file or full ZIP

---

## Deploy (Always Online — Free)

### Step 1 — Get a free Groq API key
1. Go to **[console.groq.com](https://console.groq.com)**
2. Sign up (no credit card required)
3. Create an API key → copy it

### Step 2 — Deploy to Streamlit Community Cloud
1. Go to **[share.streamlit.io](https://share.streamlit.io)**
2. Sign in with GitHub
3. Click **New app** → select `Jboy-dev/ai-website-builder` → `app.py`
4. Click **Advanced settings** → **Secrets** → paste:
   ```toml
   GROQ_API_KEY = "gsk_your_key_here"
   ```
5. Click **Deploy** — your app is live at a public URL forever

---

## Run Locally (Free, Offline)

### Option A — Ollama (no API key at all)
```bash
# 1. Install Ollama from ollama.com, then:
ollama serve
ollama pull qwen2.5-coder:7b

# 2. Clone and run
git clone https://github.com/Jboy-dev/ai-website-builder
cd ai-website-builder
bash run.sh
```

### Option B — Groq key locally
```bash
git clone https://github.com/Jboy-dev/ai-website-builder
cd ai-website-builder
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
# Edit secrets.toml and add your Groq key
pip3 install streamlit requests
python3 -m streamlit run app.py
```

---

## How It Works

1. Create a **New Project** in the sidebar
2. Type what you want: *"Make a dark portfolio with animated particles"*
3. The AI writes complete HTML/CSS/JS — live preview appears instantly
4. Keep chatting: *"Add a contact form and change colors to purple"*
5. Download or deploy to your home network

---

## AI Backends

| Backend | Where | Cost | Speed |
|---------|-------|------|-------|
| Groq (llama-3.3-70b) | Cloud ☁️ | Free | Fast |
| Ollama (qwen2.5-coder) | Local 💻 | Free | Medium |

The app auto-detects which one to use — Ollama takes priority when running locally.

---

## Best Local Models

```bash
ollama pull qwen2.5-coder:7b   # best for websites
ollama pull codellama:7b        # great for code
ollama pull llama3.2            # fast general model
```

---

## License

MIT — free to use, modify, and share.

Made by [Jboy-dev](https://github.com/Jboy-dev)
