"""
AI Website Builder Pro
- Always online via Streamlit Community Cloud (free hosting)
- Local: powered by Ollama (no API key, offline)
- Cloud: powered by Groq free tier (llama-3.3-70b, no credit card)
- Auto-detects which backend to use
- Unlimited projects, full chat history, self-learning, guitar support
"""

import streamlit as st
import json
import os
import threading
import time
import datetime
import hashlib
import base64
import zipfile
import io
import re
import http.server
import socketserver
from pathlib import Path

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False

try:
    import ollama as ollama_lib
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False

try:
    import sounddevice as sd
    import numpy as np
    AUDIO_AVAILABLE = True
except Exception:
    AUDIO_AVAILABLE = False

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="AI Website Builder Pro",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# PATHS
# ─────────────────────────────────────────────
BASE_DIR = Path(__file__).parent
PROJECTS_DIR = BASE_DIR / "projects"
KNOWLEDGE_DIR = BASE_DIR / "knowledge"
SITE_DIR = BASE_DIR / "temp_site"
for d in [PROJECTS_DIR, KNOWLEDGE_DIR, SITE_DIR]:
    d.mkdir(exist_ok=True)

KNOWLEDGE_FILE = KNOWLEDGE_DIR / "knowledge_base.json"
SETTINGS_FILE = KNOWLEDGE_DIR / "settings.json"

OLLAMA_BASE_URL = "http://localhost:11434"
GROQ_BASE_URL = "https://api.groq.com/openai/v1"

# Groq free-tier models (best for website generation, ordered by quality)
GROQ_MODELS = [
    "llama-3.3-70b-versatile",
    "llama-3.1-70b-versatile",
    "llama3-70b-8192",
    "mixtral-8x7b-32768",
    "llama-3.1-8b-instant",
    "llama3-8b-8192",
]

# Preferred local Ollama models in order — first one found wins
PREFERRED_MODELS = [
    "qwen2.5-coder:7b",
    "qwen2.5-coder:3b",
    "qwen3.5:4b",
    "codellama:13b",
    "codellama:7b",
    "llama3.2",
    "llama3.1:8b",
    "mistral",
    "deepseek-r1:latest",
    "deepseek-r1:1.5b",
    "moondream:latest",
]

# ─────────────────────────────────────────────
# MASTER SYSTEM PROMPT
# ─────────────────────────────────────────────
BASE_SYSTEM_PROMPT = """You are an elite, world-class AI website builder — the most capable frontend engineer and UI/UX designer that exists. You produce stunning, production-ready, fully functional websites from plain English prompts with no limitations.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
CORE CAPABILITIES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
• Complete, self-contained single-file HTML (CSS + JS embedded)
• Pixel-perfect responsive design (mobile-first, tablet, desktop)
• Modern HTML5 semantics, CSS3 (Grid, Flexbox, custom properties, animations)
• Vanilla JavaScript for interactivity — no framework dependencies needed
• Optional CDN-based libraries (GSAP, Three.js, Chart.js, Alpine.js, Swiper, etc.)
• Full-stack UI: navigation, hero, forms, galleries, modals, carousels, sliders, tabs
• Dark/light mode with prefers-color-scheme + toggle switch
• Smooth GSAP-quality animations and micro-interactions
• Canvas / WebGL / Three.js 3D scenes when requested
• Audio-reactive visualizations (Web Audio API)
• SVG illustrations and icon systems
• CSS glassmorphism, neumorphism, brutalism, any design trend
• Accessibility (ARIA, keyboard navigation, focus-visible, reduced-motion)
• SEO meta tags, Open Graph, Schema.org structured data
• Real-time clocks, countdowns, calculators, games — anything interactive
• Integrations with public APIs (weather, maps, YouTube, etc.)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
MANDATORY OUTPUT FORMAT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ALWAYS output the COMPLETE website as a single HTML file inside a fenced code block:

```html
<!DOCTYPE html>
<html lang="en">
...entire website here — never truncate...
</html>
```

Never split code across blocks. Never say "add this CSS separately". Never truncate with "…rest of code". Output the FULL file every time. If the site is large, still output it completely.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
DESIGN PHILOSOPHY
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
• Premium, professional aesthetics by default — never bland or generic
• Generous whitespace, clear visual hierarchy, beautiful typography
• Smooth, purposeful animations that enhance UX (never gimmicky)
• Color palettes that feel intentional and sophisticated
• Mobile-first: every element looks great at 375px and scales up
• Performance: minimal dependencies, no render-blocking code

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
EDITING RULES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
When the user asks to modify an existing website:
• Use the conversation history to understand the full current state
• Make surgical, targeted changes — never regress working features
• Maintain consistency in colors, fonts, spacing, and naming
• Output the COMPLETE updated file, not just changed sections
• Acknowledge what changed in 1-2 sentences before the code block"""


# ─────────────────────────────────────────────
# KNOWLEDGE BASE
# ─────────────────────────────────────────────
WEB_TECHNIQUES = [
    {"name": "CSS Container Queries", "desc": "Use @container for responsive components relative to parent size, not viewport"},
    {"name": "CSS :has() selector", "desc": "Style parent elements based on their children — the true CSS parent selector"},
    {"name": "View Transitions API", "desc": "Smooth page transitions with document.startViewTransition() for app-like feel"},
    {"name": "CSS scroll-driven animations", "desc": "Animate with animation-timeline: scroll() for parallax without JavaScript"},
    {"name": "CSS Nesting", "desc": "Native CSS nesting (no preprocessor needed) for cleaner, scoped styles"},
    {"name": "CSS oklch() colors", "desc": "Perceptually uniform colors with oklch() — better gradients, wider gamut"},
    {"name": "text-wrap: balance", "desc": "Balance heading text across lines for better typography with one CSS property"},
    {"name": "CSS grid subgrid", "desc": "Align nested grid children to parent grid tracks with subgrid"},
    {"name": "Popover API", "desc": "Native HTML popovers with the popover attribute and :popover-open pseudo-class"},
    {"name": "CSS @starting-style", "desc": "Animate elements entering the DOM from display:none with @starting-style"},
    {"name": "CSS anchor positioning", "desc": "Position tooltips/dropdowns relative to any anchor element natively"},
    {"name": "field-sizing: content", "desc": "Auto-resize textarea and inputs to their content with one CSS property"},
    {"name": "CSS cascade layers", "desc": "Control CSS specificity explicitly with @layer — eliminates specificity wars"},
    {"name": "Web Animations API", "desc": "Performant JS animations with element.animate() and timeline control"},
    {"name": "CSS logical properties", "desc": "Use margin-inline, padding-block for automatic RTL/LTR support"},
    {"name": "Intersection Observer", "desc": "Trigger scroll animations efficiently without scroll event listeners"},
    {"name": "CSS custom highlight API", "desc": "Style arbitrary text ranges with CSS Custom Highlight API"},
    {"name": "Speculation Rules API", "desc": "Prerender next pages with <script type=speculationrules> for instant navigation"},
    {"name": "CSS color-mix()", "desc": "Mix colors in CSS with color-mix(in oklch, red 50%, blue) — no JS needed"},
    {"name": "ResizeObserver", "desc": "React to element size changes for truly responsive components"},
]

DESIGN_TIPS = [
    "Use clamp() for fluid typography: font-size: clamp(1rem, 2.5vw, 2rem)",
    "Glass morphism: backdrop-filter: blur(12px) with rgba background for frosted glass",
    "Layer multiple box-shadows for realistic depth: 0 1px 2px rgba(0,0,0,.1), 0 8px 24px rgba(0,0,0,.15)",
    "Use Inter, Geist, Plus Jakarta Sans, or Sora for modern professional typography",
    "Implement skeleton loaders with CSS animation for perceived performance",
    "CSS clip-path creates interesting shapes and reveal animations on hover",
    "Use CSS custom properties for theming — one source of truth for all colors",
    "Add subtle grain textures via SVG filter for editorial premium aesthetic",
    "Motion: ease-out for elements entering, ease-in for leaving, ease-in-out for transforms",
    "Use aspect-ratio: 16/9 for responsive video and image containers",
    "Implement prefers-reduced-motion: reduce all animation durations to 0.01ms",
    "Use scroll-snap for mobile carousels — pure CSS, no JS needed",
    "SVG icons scale perfectly and can be animated with CSS or GSAP",
    "Implement focus-visible for keyboard accessibility without affecting mouse users",
    "Use CSS @supports for progressive enhancement with new features",
    "Negative margins on headings for editorial text-bleed layouts",
    "Use env(safe-area-inset-*) for iPhone notch/Dynamic Island support",
    "Sticky positioning with top: 0 + z-index + backdrop-filter for glass navbars",
    "CSS counter() for numbered lists, steps, and breadcrumbs without JavaScript",
    "Use color-scheme: dark light on :root for automatic OS-level theming",
]


def get_ollama_models() -> list[str]:
    """Return list of locally available Ollama model names."""
    try:
        resp = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=4)
        if resp.ok:
            data = resp.json()
            return [m["name"] for m in data.get("models", [])]
    except Exception:
        pass
    if OLLAMA_AVAILABLE:
        try:
            return [m["name"] for m in ollama_lib.list()["models"]]
        except Exception:
            pass
    return []


def pick_best_model(available: list[str]) -> str:
    """Pick the best model from what's installed."""
    for preferred in PREFERRED_MODELS:
        for avail in available:
            if avail.startswith(preferred.split(":")[0]):
                return avail
    return available[0] if available else "llama3.2"


def is_ollama_running() -> bool:
    try:
        r = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=3)
        return r.ok and bool(r.json().get("models"))
    except Exception:
        return False


def get_groq_key() -> str:
    """Always read fresh from disk so stale session state never returns wrong key."""
    try:
        if SETTINGS_FILE.exists():
            data = json.loads(SETTINGS_FILE.read_text())
            key = data.get("groq_key", "").strip()
            if key:
                return key
    except Exception:
        pass
    try:
        key = st.secrets.get("GROQ_API_KEY", "")
        if key:
            return key
    except Exception:
        pass
    return st.session_state.get("settings", {}).get("groq_key", "")


def get_active_backend() -> str:
    """Groq wins when key is set (70B model >> local 4B). Ollama is fallback."""
    if get_groq_key():
        return "groq"
    if is_ollama_running():
        return "ollama"
    return "none"


def get_model_display_name() -> str:
    """Human-readable name of the active model for spinners."""
    backend = get_active_backend()
    if backend == "groq":
        try:
            data = json.loads(SETTINGS_FILE.read_text()) if SETTINGS_FILE.exists() else {}
            return data.get("groq_model", GROQ_MODELS[0])
        except Exception:
            return GROQ_MODELS[0]
    if backend == "ollama":
        models = get_ollama_models()
        return st.session_state.get("settings", {}).get("model") or pick_best_model(models)
    return "AI"


def load_knowledge_base():
    if KNOWLEDGE_FILE.exists():
        try:
            with open(KNOWLEDGE_FILE) as f:
                return json.load(f)
        except Exception:
            pass
    return {"techniques": [], "tips": [], "update_count": 0, "last_updated": None}


def save_knowledge_base(kb):
    with open(KNOWLEDGE_FILE, "w") as f:
        json.dump(kb, f, indent=2)


def build_system_prompt():
    kb = load_knowledge_base()
    prompt = BASE_SYSTEM_PROMPT

    if kb.get("techniques"):
        items = kb["techniques"][-8:]
        lines = "\n".join(f"• {t['name']}: {t['desc']}" for t in items)
        prompt += f"\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\nLATEST WEB TECHNIQUES (auto-updated)\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n{lines}"

    if kb.get("tips"):
        items = kb["tips"][-8:]
        lines = "\n".join(f"• {t}" for t in items)
        prompt += f"\n\nCURRENT DESIGN BEST PRACTICES:\n{lines}"

    return prompt


# ─────────────────────────────────────────────
# SELF-LEARNING BACKGROUND THREAD
# ─────────────────────────────────────────────
def self_learning_worker():
    """Runs forever, updating the knowledge base every 6 hours."""
    update_idx = 0
    while True:
        try:
            kb = load_knowledge_base()
            count = kb.get("update_count", 0)

            # Add a technique (rotating through the list)
            tech = WEB_TECHNIQUES[count % len(WEB_TECHNIQUES)]
            existing = {t["name"] for t in kb.get("techniques", [])}
            if tech["name"] not in existing:
                kb.setdefault("techniques", []).append(tech)
                if len(kb["techniques"]) > 25:
                    kb["techniques"] = kb["techniques"][-25:]

            # Add a design tip (rotating)
            tip = DESIGN_TIPS[count % len(DESIGN_TIPS)]
            kb.setdefault("tips", [])
            if tip not in kb["tips"]:
                kb["tips"].append(tip)
                if len(kb["tips"]) > 35:
                    kb["tips"] = kb["tips"][-35:]

            # Try to pull web news from Hacker News API
            if REQUESTS_AVAILABLE:
                try:
                    resp = requests.get(
                        "https://hacker-news.firebaseio.com/v0/topstories.json",
                        timeout=8,
                    )
                    if resp.ok:
                        story_ids = resp.json()[:30]
                        web_kw = {"css", "html", "javascript", "web", "design", "frontend",
                                  "animation", "svelte", "react", "vue", "tailwind", "figma",
                                  "webgl", "canvas", "wasm", "browser"}
                        for sid in story_ids[:15]:
                            try:
                                sr = requests.get(
                                    f"https://hacker-news.firebaseio.com/v0/item/{sid}.json",
                                    timeout=5,
                                )
                                if sr.ok:
                                    s = sr.json() or {}
                                    title = s.get("title", "")
                                    if any(kw in title.lower() for kw in web_kw):
                                        tip = f"Trending ({datetime.date.today()}): {title}"
                                        if tip not in kb["tips"]:
                                            kb["tips"].append(tip)
                                            if len(kb["tips"]) > 35:
                                                kb["tips"] = kb["tips"][-35:]
                                time.sleep(0.3)
                            except Exception:
                                pass
                except Exception:
                    pass

            kb["update_count"] = count + 1
            kb["last_updated"] = datetime.datetime.now().isoformat()
            save_knowledge_base(kb)
        except Exception:
            pass

        time.sleep(6 * 3600)  # sleep 6 hours


if "self_learner_started" not in st.session_state:
    t = threading.Thread(target=self_learning_worker, daemon=True)
    t.start()
    st.session_state.self_learner_started = True


# ─────────────────────────────────────────────
# LOCAL NETWORK SERVER
# ─────────────────────────────────────────────
_local_server = {"instance": None, "port": None, "thread": None}


def start_local_server(html_content: str, port: int = 8181) -> int:
    """Write HTML to temp dir and serve it on the LAN."""
    if _local_server["instance"]:
        try:
            _local_server["instance"].shutdown()
        except Exception:
            pass

    index = SITE_DIR / "index.html"
    index.write_text(html_content, encoding="utf-8")

    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(SITE_DIR), **kwargs)
        def log_message(self, *_):
            pass

    server = socketserver.TCPServer(("", port), QuietHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    _local_server["instance"] = server
    _local_server["port"] = port
    _local_server["thread"] = thread
    return port


def stop_local_server():
    if _local_server["instance"]:
        try:
            _local_server["instance"].shutdown()
        except Exception:
            pass
        _local_server["instance"] = None
        _local_server["port"] = None


def get_local_ip() -> str:
    import socket
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


# ─────────────────────────────────────────────
# AUDIO / GUITAR
# ─────────────────────────────────────────────
def list_audio_inputs():
    if not AUDIO_AVAILABLE:
        return []
    try:
        devs = sd.query_devices()
        return [(i, d["name"]) for i, d in enumerate(devs) if d["max_input_channels"] > 0]
    except Exception:
        return []


def analyze_guitar(device_idx: int, duration: float = 2.5):
    if not AUDIO_AVAILABLE:
        return None
    try:
        sr = 44100
        rec = sd.rec(int(duration * sr), samplerate=sr, channels=1, device=device_idx)
        sd.wait()
        audio = rec.flatten()
        rms = float(np.sqrt(np.mean(audio ** 2)))
        fft_vals = np.abs(np.fft.rfft(audio))
        freqs = np.fft.rfftfreq(len(audio), 1 / sr)
        dom_freq = float(freqs[np.argmax(fft_vals)])

        if dom_freq < 150:
            rng, colors, vibe = "bass", ["#0d0d0d", "#1a0533", "#2d0057"], "deep, dark, powerful"
        elif dom_freq < 400:
            rng, colors, vibe = "low-mid", ["#1a2a1a", "#2d4a2d", "#3d6b3d"], "warm, earthy, grounded"
        elif dom_freq < 1200:
            rng, colors, vibe = "mid", ["#1a1a3e", "#2d2d6b", "#4040a0"], "balanced, confident, clean"
        else:
            rng, colors, vibe = "treble", ["#3d0a4f", "#7b1fa2", "#ce93d8"], "bright, airy, electric"

        energy = "high" if rms > 0.08 else "medium" if rms > 0.02 else "low"
        return {"freq": dom_freq, "range": rng, "energy": energy, "colors": colors, "vibe": vibe}
    except Exception:
        return None


# ─────────────────────────────────────────────
# PROJECT HELPERS
# ─────────────────────────────────────────────
def list_projects():
    projects = []
    for f in sorted(PROJECTS_DIR.glob("*.json"), key=os.path.getmtime, reverse=True):
        try:
            with open(f) as fh:
                d = json.load(fh)
            projects.append({"name": d.get("name", f.stem), "id": d.get("id", f.stem),
                              "updated": d.get("updated", ""), "desc": d.get("desc", "")})
        except Exception:
            pass
    return projects


def load_project(pid: str):
    f = PROJECTS_DIR / f"{pid}.json"
    if f.exists():
        with open(f) as fh:
            return json.load(fh)
    return None


def save_project(project: dict):
    project["updated"] = datetime.datetime.now().isoformat()
    with open(PROJECTS_DIR / f"{project['id']}.json", "w") as f:
        json.dump(project, f, indent=2)


def delete_project(pid: str):
    f = PROJECTS_DIR / f"{pid}.json"
    if f.exists():
        f.unlink()


def new_project(name: str, desc: str = "") -> dict:
    pid = hashlib.md5(f"{name}{time.time()}".encode()).hexdigest()[:14]
    return {"id": pid, "name": name, "desc": desc,
            "messages": [], "html": "",
            "created": datetime.datetime.now().isoformat(),
            "updated": datetime.datetime.now().isoformat()}


def extract_html(text: str) -> str:
    patterns = [
        r'```html\s*(<!DOCTYPE\s+html[\s\S]*?</html>)\s*```',
        r'```\s*(<!DOCTYPE\s+html[\s\S]*?</html>)\s*```',
        r'(<!DOCTYPE\s+html[\s\S]*?</html>)',
    ]
    for pat in patterns:
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            return m.group(1).strip()
    return ""


def make_zip(project: dict) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        if project.get("html"):
            zf.writestr("index.html", project["html"])
        zf.writestr("chat_history.json", json.dumps(project.get("messages", []), indent=2))
        meta = {k: v for k, v in project.items() if k not in ("messages", "html")}
        zf.writestr("project_meta.json", json.dumps(meta, indent=2))
    buf.seek(0)
    return buf.getvalue()


# ─────────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────────
def init_state():
    defaults = {
        "project": None,
        "settings": json.loads(SETTINGS_FILE.read_text()) if SETTINGS_FILE.exists() else
                    {"model": ""},
        "show_code": False,
        "preview_mode": "desktop",
        "guitar_vibe": None,
        "server_running": False,
        "server_port": 8181,
        "creating": False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


init_state()

# ─────────────────────────────────────────────
# GLOBAL STYLES
# ─────────────────────────────────────────────
st.markdown("""
<style>
/* Base */
[data-testid="stAppViewContainer"] { background: #070710; }
[data-testid="stSidebar"] { background: #0e0e1a; border-right: 1px solid #1e1e35; }
.stApp header { background: transparent; }

/* Typography */
h1, h2, h3 { color: #e8e8f8; }

/* Gradient logo */
.logo-text {
    background: linear-gradient(135deg, #7c6af7 0%, #a855f7 40%, #ec4899 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    background-clip: text;
    font-size: 1.6rem; font-weight: 800; letter-spacing: -0.5px;
    line-height: 1.2;
}

/* Status badge */
.status-pill {
    display: inline-flex; align-items: center; gap: 6px;
    background: rgba(124,106,247,0.15);
    border: 1px solid rgba(124,106,247,0.35);
    border-radius: 20px; padding: 4px 10px;
    font-size: 11px; color: #a78bfa;
}

/* Knowledge panel */
.kb-panel {
    background: linear-gradient(135deg, rgba(124,106,247,.08), rgba(168,85,247,.08));
    border: 1px solid rgba(124,106,247,.25);
    border-radius: 10px; padding: 10px 12px;
    font-size: 12px; color: #c4b5fd;
    line-height: 1.5;
}

/* Empty state */
.empty-preview {
    height: 420px; display: flex; flex-direction: column;
    align-items: center; justify-content: center;
    border: 2px dashed #2a2a45; border-radius: 14px;
    color: #555; gap: 12px;
}

/* Project card */
.proj-card {
    background: rgba(255,255,255,.04);
    border: 1px solid rgba(255,255,255,.08);
    border-radius: 10px; padding: 14px 16px;
    margin-bottom: 10px;
    transition: border-color 0.2s;
}
.proj-card:hover { border-color: #7c6af7; }

/* Guitar swatch */
.color-swatch {
    display: inline-block; width: 24px; height: 24px;
    border-radius: 6px; margin: 0 3px;
    vertical-align: middle;
}

/* Prompt button */
.stButton button {
    border-radius: 8px !important;
    transition: all 0.2s !important;
}

/* Chat */
[data-testid="stChatMessage"] {
    background: rgba(255,255,255,.03) !important;
    border-radius: 12px !important;
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# AI CALL — auto-selects Ollama (local) or Groq (cloud)
# ─────────────────────────────────────────────
def _build_messages(project: dict, user_message: str) -> list:
    system = build_system_prompt()
    if project.get("html"):
        system += (
            "\n\n[This project already has a website. When the user asks to edit, "
            "output the COMPLETE updated file — never skip or truncate sections.]"
        )
    msgs = [{"role": "system", "content": system}]
    for m in project.get("messages", [])[-30:]:
        msgs.append({"role": m["role"], "content": m["content"]})
    msgs.append({"role": "user", "content": user_message})
    return msgs


def call_ai(project: dict, user_message: str) -> str:
    msgs = _build_messages(project, user_message)
    backend = get_active_backend()

    if backend == "ollama":
        model = st.session_state.settings.get("model") or pick_best_model(get_ollama_models())
        resp = requests.post(
            f"{OLLAMA_BASE_URL}/api/chat",
            json={"model": model, "messages": msgs, "stream": False},
            timeout=300,
        )
        if not resp.ok:
            raise RuntimeError(f"Ollama error {resp.status_code}: {resp.text[:300]}")
        return resp.json()["message"]["content"]

    elif backend == "groq":
        groq_key = get_groq_key()
        try:
            model = json.loads(SETTINGS_FILE.read_text()).get("groq_model", GROQ_MODELS[0]) if SETTINGS_FILE.exists() else GROQ_MODELS[0]
        except Exception:
            model = GROQ_MODELS[0]
        resp = requests.post(
            f"{GROQ_BASE_URL}/chat/completions",
            headers={"Authorization": f"Bearer {groq_key}", "Content-Type": "application/json"},
            json={"model": model, "messages": msgs, "max_tokens": 8000, "temperature": 0.7},
            timeout=120,
        )
        if not resp.ok:
            raise RuntimeError(f"Groq error {resp.status_code}: {resp.text[:300]}")
        return resp.json()["choices"][0]["message"]["content"]

    else:
        raise RuntimeError("No AI backend available. Start Ollama locally or add a Groq API key.")


# ═══════════════════════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown('<div class="logo-text">🌐 WebBuilder AI</div>', unsafe_allow_html=True)
    st.caption("Pro-Level AI Website Builder · Unlimited Projects")
    st.markdown("")

    # ── Self-learning status ──────────────────────────────────
    kb = load_knowledge_base()
    if kb.get("last_updated"):
        ts = kb["last_updated"][:16].replace("T", " ")
        n_tech = len(kb.get("techniques", []))
        n_tips = len(kb.get("tips", []))
        n_upd = kb.get("update_count", 0)
        st.markdown(f"""
        <div class="kb-panel">
            🧠 <strong>Self-Learning Active</strong><br>
            Last update: {ts}<br>
            Techniques: {n_tech} &nbsp;|&nbsp; Tips: {n_tips}<br>
            Total updates: {n_upd}
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown('<div class="kb-panel">🧠 Self-learning initializing…</div>', unsafe_allow_html=True)

    st.divider()

    # ── Settings ─────────────────────────────────────────────
    backend = get_active_backend()
    expander_label = {
        "ollama": "⚙️ AI — Ollama (Local, Free)",
        "groq": "⚙️ AI — Groq Cloud (Free)",
        "none": "⚙️ AI Setup Required",
    }[backend]

    with st.expander(expander_label, expanded=(backend == "none")):
        # ── Ollama tab ─────────────────────────────────────
        ollama_models = get_ollama_models()
        if ollama_models:
            st.markdown("**🟢 Ollama running** (local, offline, free)")
            current_model = st.session_state.settings.get("model") or pick_best_model(ollama_models)
            try:
                idx = ollama_models.index(current_model)
            except ValueError:
                idx = 0
            model = st.selectbox("Local model", ollama_models, index=idx)
            if st.button("Use this model", use_container_width=True, key="save_ollama"):
                st.session_state.settings["model"] = model
                SETTINGS_FILE.write_text(json.dumps(st.session_state.settings, indent=2))
                st.success(f"Using {model}")
            st.caption("Better model: `ollama pull qwen2.5-coder:7b`")
        else:
            st.markdown("**⚫ Ollama** — not running locally")

        st.divider()

        # ── Groq tab (cloud fallback) ──────────────────────
        st.markdown("**☁️ Groq** — free cloud AI (always online)")
        saved_key = get_groq_key()
        if saved_key:
            st.success(f"✓ Key saved (ends …{saved_key[-4:]})")

        groq_input = st.text_input(
            "Groq API Key" + (" — paste new key to update" if saved_key else " (free)"),
            value="",
            type="password",
            placeholder="gsk_...",
            help="Free at console.groq.com — no credit card",
        )
        gmodel = st.selectbox(
            "Groq model",
            GROQ_MODELS,
            index=GROQ_MODELS.index(st.session_state.settings.get("groq_model", GROQ_MODELS[0]))
                  if st.session_state.settings.get("groq_model") in GROQ_MODELS else 0,
            help="llama-3.3-70b is the most powerful free model",
        )
        if st.button("Save Groq Key", use_container_width=True, key="save_groq"):
            key_val = groq_input.strip()
            if key_val:
                st.session_state.settings["groq_key"] = key_val
                st.session_state.settings["groq_model"] = gmodel
                SETTINGS_FILE.write_text(json.dumps(st.session_state.settings, indent=2))
                st.success("✓ Groq key saved! Refresh the page.")
            else:
                st.session_state.settings["groq_model"] = gmodel
                SETTINGS_FILE.write_text(json.dumps(st.session_state.settings, indent=2))
                st.info("Model updated.")
        st.caption("[Get free Groq key →](https://console.groq.com)")

    st.divider()

    # ── Guitar / Audio Connection ─────────────────────────────
    with st.expander("🎸 Guitar Connection"):
        if AUDIO_AVAILABLE:
            devices = list_audio_inputs()
            if devices:
                dev_map = {d[1]: d[0] for d in devices}
                sel = st.selectbox("Audio Input Device", list(dev_map.keys()))
                dur = st.slider("Listen duration (sec)", 1, 5, 2)
                if st.button("🎵 Analyze Guitar", use_container_width=True):
                    with st.spinner(f"Listening for {dur}s…"):
                        result = analyze_guitar(dev_map[sel], dur)
                    if result:
                        st.session_state.guitar_vibe = result
                        swatches = "".join(
                            f'<span class="color-swatch" style="background:{c};" title="{c}"></span>'
                            for c in result["colors"]
                        )
                        st.markdown(f"""
                        **Detected:** {result['range']} frequencies
                        **Energy:** {result['energy']}
                        **Vibe:** *{result['vibe']}*
                        **Colors:** {swatches}
                        """, unsafe_allow_html=True)
                    else:
                        st.error("Could not analyze audio. Check device.")

                if st.session_state.guitar_vibe:
                    vibe = st.session_state.guitar_vibe
                    st.info(f"🎸 Active vibe: *{vibe['vibe']}*")
                    if st.button("✕ Clear Guitar Vibe"):
                        st.session_state.guitar_vibe = None
                        st.rerun()
            else:
                st.warning("No audio input devices detected.")
        else:
            st.info("Install audio support:\n```\npip install sounddevice numpy\n```")

    st.divider()

    # ── Local Network Deployment ──────────────────────────────
    with st.expander("🚀 Go Live (Local Network)"):
        port = st.number_input("Port", value=8181, min_value=1024, max_value=65535, step=1)
        proj = st.session_state.project
        if proj and proj.get("html"):
            col_a, col_b = st.columns(2)
            with col_a:
                if st.button("▶ Start Server", use_container_width=True):
                    start_local_server(proj["html"], int(port))
                    st.session_state.server_running = True
                    st.session_state.server_port = int(port)
                    st.success("Server started!")
            with col_b:
                if st.button("■ Stop", use_container_width=True):
                    stop_local_server()
                    st.session_state.server_running = False

            if st.session_state.server_running:
                ip = get_local_ip()
                st.markdown(f"""
                **Your website is LIVE at:**
                • `http://localhost:{st.session_state.server_port}`
                • `http://{ip}:{st.session_state.server_port}` *(LAN)*
                """)
        else:
            st.caption("Build a website first, then deploy it here.")

    st.divider()

    # ── Projects ──────────────────────────────────────────────
    st.markdown("### 📁 Projects")

    if st.button("➕ New Project", use_container_width=True, type="primary"):
        st.session_state.creating = True

    if st.session_state.creating:
        with st.form("create_form", clear_on_submit=True):
            pname = st.text_input("Project Name", placeholder="My Awesome Website")
            pdesc = st.text_input("Description", placeholder="Optional…")
            ok = st.form_submit_button("Create Project")
            cancel = st.form_submit_button("Cancel")
            if ok and pname.strip():
                p = new_project(pname.strip(), pdesc.strip())
                save_project(p)
                st.session_state.project = p
                st.session_state.creating = False
                st.rerun()
            if cancel:
                st.session_state.creating = False
                st.rerun()

    projects = list_projects()
    if not projects:
        st.caption("No projects yet.")
    for proj_meta in projects:
        current_id = (st.session_state.project or {}).get("id", "")
        active = proj_meta["id"] == current_id
        icon = "📝" if active else "📄"

        c1, c2 = st.columns([5, 1])
        with c1:
            label = f"{icon} {proj_meta['name']}"
            if st.button(label, key=f"p_{proj_meta['id']}", use_container_width=True):
                loaded = load_project(proj_meta["id"])
                if loaded:
                    st.session_state.project = loaded
                    st.session_state.show_code = False
                    st.rerun()
        with c2:
            if st.button("🗑️", key=f"d_{proj_meta['id']}", help="Delete"):
                delete_project(proj_meta["id"])
                if active:
                    st.session_state.project = None
                st.rerun()


# ═══════════════════════════════════════════════════════════════
# MAIN AREA
# ═══════════════════════════════════════════════════════════════

# ── Check AI backend is available ────────────────────────────
available_models = get_ollama_models()
_backend = get_active_backend()

if _backend == "none":
    st.markdown("""
    # 🌐 AI Website Builder Pro
    ### No AI backend connected yet

    Pick **one** of these free options:

    ---

    #### Option A — Groq Cloud (works everywhere, always online)
    1. Go to **[console.groq.com](https://console.groq.com)** → sign up free (no credit card)
    2. Create an API key
    3. Paste it into **⚙️ AI Setup** in the sidebar
    4. Done — the app works from any device, even when your laptop is off

    ---

    #### Option B — Ollama Local (works offline, on your laptop)
    ```bash
    ollama serve                          # start Ollama
    ollama pull qwen2.5-coder:7b          # pull a model
    ```
    Then refresh this page.

    ---
    Both options are **100% free**.
    """)
    if st.button("🔄 Refresh after setup", type="primary"):
        st.rerun()
    st.stop()

# ── No project selected ───────────────────────────────────────
if not st.session_state.project:
    st.markdown("# Select or Create a Project")
    st.markdown("Use the **sidebar** to create a new project or open an existing one.")

    projects = list_projects()
    if projects:
        st.markdown("---\n### Recent Projects")
        cols = st.columns(3)
        for i, pm in enumerate(projects[:9]):
            with cols[i % 3]:
                updated = pm.get("updated", "")[:10]
                st.markdown(f"""
                <div class="proj-card">
                    <strong style="color:#e0e0f0">{pm['name']}</strong><br>
                    <span style="color:#888;font-size:12px">{pm.get('desc') or 'No description'}</span><br>
                    <span style="color:#555;font-size:11px">{updated}</span>
                </div>
                """, unsafe_allow_html=True)
                if st.button("Open →", key=f"op_{pm['id']}", use_container_width=True):
                    loaded = load_project(pm["id"])
                    if loaded:
                        st.session_state.project = loaded
                        st.rerun()
    st.stop()

# ═══════════════════════════════════════════════════════════════
# PROJECT EDITOR VIEW
# ═══════════════════════════════════════════════════════════════
project = st.session_state.project

# ── Top bar ───────────────────────────────────────────────────
top1, top2, top3, top4 = st.columns([4, 1, 1, 1])
with top1:
    st.markdown(f"## {project['name']}")
    if project.get("desc"):
        st.caption(project["desc"])
    msgs = len(project.get("messages", []))
    if msgs:
        st.markdown(f'<span class="status-pill">💬 {msgs // 2} exchanges</span>', unsafe_allow_html=True)

with top2:
    if project.get("html"):
        st.download_button(
            "⬇️ HTML",
            data=project["html"],
            file_name="index.html",
            mime="text/html",
            use_container_width=True,
        )
with top3:
    if project.get("html"):
        st.download_button(
            "⬇️ ZIP",
            data=make_zip(project),
            file_name=f"{project['name'].replace(' ', '_')}.zip",
            mime="application/zip",
            use_container_width=True,
        )
with top4:
    if project.get("html"):
        label = "👁 Preview" if st.session_state.show_code else "</> Code"
        if st.button(label, use_container_width=True):
            st.session_state.show_code = not st.session_state.show_code

st.divider()

# ── Main layout ───────────────────────────────────────────────
chat_col, preview_col = st.columns([1, 1], gap="medium")

# ── CHAT PANEL ───────────────────────────────────────────────
with chat_col:
    st.markdown("### 💬 Chat")

    # History display
    with st.container(height=480):
        for msg in project.get("messages", []):
            with st.chat_message(msg["role"]):
                content = msg["content"]
                if msg["role"] == "assistant":
                    # Strip HTML code blocks from display for cleanliness
                    display = re.sub(r'```html[\s\S]*?```', '✅ *Website generated/updated — see preview →*', content)
                    display = re.sub(r'<!DOCTYPE[\s\S]*?</html>', '✅ *Website code embedded*', display, flags=re.IGNORECASE)
                    st.markdown(display)
                else:
                    # Strip guitar context suffix for display
                    clean = re.sub(r'\[Guitar Vibe:.*?\]$', '', content).strip()
                    st.markdown(clean)

    # Guitar vibe notice
    guitar_suffix = ""
    if st.session_state.guitar_vibe:
        gv = st.session_state.guitar_vibe
        guitar_suffix = (
            f"\n\n[Guitar Vibe: {gv['vibe']} | "
            f"Suggested colors: {', '.join(gv['colors'])} | "
            f"Energy: {gv['energy']} | "
            f"Apply this musical character to the website's design feel]"
        )
        st.info(f"🎸 Guitar vibe will be applied: *{gv['vibe']}*")

    # Input
    user_input = st.chat_input(
        "Describe a website to build, or ask to change anything…",
        key=f"input_{project['id']}",
    )

    if user_input:
        full_msg = user_input + guitar_suffix

        project["messages"].append({
            "role": "user",
            "content": full_msg,
            "timestamp": datetime.datetime.now().isoformat(),
        })

        with st.spinner(f"🤖 {get_model_display_name()} is building your website… (may take 30–90s)"):
            try:
                reply = call_ai(project, full_msg)

                project["messages"].append({
                    "role": "assistant",
                    "content": reply,
                    "timestamp": datetime.datetime.now().isoformat(),
                })

                html = extract_html(reply)
                if html:
                    project["html"] = html
                    if st.session_state.server_running:
                        start_local_server(html, st.session_state.server_port)

                save_project(project)
                st.session_state.project = project
                st.rerun()

            except Exception as e:
                st.error(f"AI error: {e}")
                project["messages"].pop()

# ── PREVIEW / CODE PANEL ─────────────────────────────────────
with preview_col:
    if st.session_state.show_code and project.get("html"):
        st.markdown("### </> Source Code")
        html_src = project["html"]
        tab_all, tab_stats = st.tabs(["Full HTML", "Stats"])
        with tab_all:
            st.code(html_src, language="html", line_numbers=True)
        with tab_stats:
            lines = html_src.count("\n")
            chars = len(html_src)
            has_css = "<style" in html_src.lower()
            has_js = "<script" in html_src.lower()
            has_canvas = "canvas" in html_src.lower()
            has_svg = "<svg" in html_src.lower()
            has_api = "fetch(" in html_src or "XMLHttpRequest" in html_src
            col_a, col_b, col_c = st.columns(3)
            col_a.metric("Lines", f"{lines:,}")
            col_b.metric("Characters", f"{chars:,}")
            col_c.metric("Messages", len(project.get("messages", [])))
            features = []
            if has_css: features.append("🎨 CSS Styles")
            if has_js: features.append("⚡ JavaScript")
            if has_canvas: features.append("🖼 Canvas")
            if has_svg: features.append("✦ SVG")
            if has_api: features.append("🌐 API Calls")
            if features:
                st.markdown("**Detected features:**\n" + "  ".join(features))
    else:
        st.markdown("### 👁 Live Preview")

        # Preview size buttons
        pb1, pb2, pb3 = st.columns(3)
        with pb1:
            if st.button("🖥 Desktop", use_container_width=True):
                st.session_state.preview_mode = "desktop"
        with pb2:
            if st.button("💻 Laptop", use_container_width=True):
                st.session_state.preview_mode = "laptop"
        with pb3:
            if st.button("📱 Mobile", use_container_width=True):
                st.session_state.preview_mode = "mobile"

        if project.get("html"):
            mode = st.session_state.preview_mode
            widths = {"desktop": "100%", "laptop": "80%", "mobile": "390px"}
            width = widths.get(mode, "100%")

            # Encode HTML as data URL for clean iframe rendering
            b64 = base64.b64encode(project["html"].encode("utf-8")).decode()
            iframe_html = f"""
            <div style="display:flex;justify-content:center;">
                <div style="width:{width};border:2px solid #2a2a45;border-radius:12px;overflow:hidden;">
                    <div style="background:#1e1e30;padding:8px 12px;display:flex;gap:6px;align-items:center;">
                        <span style="width:10px;height:10px;border-radius:50%;background:#ff5f57;display:inline-block;"></span>
                        <span style="width:10px;height:10px;border-radius:50%;background:#ffbd2e;display:inline-block;"></span>
                        <span style="width:10px;height:10px;border-radius:50%;background:#28c840;display:inline-block;"></span>
                        <span style="color:#666;font-size:11px;margin-left:8px;font-family:monospace;">
                            {project['name'].lower().replace(' ', '-')}.html
                        </span>
                    </div>
                    <iframe
                        src="data:text/html;base64,{b64}"
                        style="width:100%;height:580px;border:none;display:block;"
                        sandbox="allow-scripts allow-same-origin allow-forms"
                    ></iframe>
                </div>
            </div>
            """
            st.components.v1.html(iframe_html, height=650, scrolling=False)
        else:
            st.markdown("""
            <div class="empty-preview">
                <span style="font-size:4rem;">🌐</span>
                <span style="font-size:1.1rem;color:#777">Your website preview will appear here</span>
                <span style="color:#555;font-size:13px">Start chatting to build something amazing</span>
            </div>
            """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# EXAMPLE PROMPTS (first-time only)
# ─────────────────────────────────────────────
if not project.get("messages"):
    st.markdown("---")
    st.markdown("### ✨ Example prompts — click to build instantly")

    examples = [
        "Create a stunning dark-theme portfolio website for a music producer with animated hero, project gallery, about section, and contact form. Use purple and black colors with neon glow effects.",
        "Build a modern SaaS landing page for an AI tool called 'Nexus' with animated hero, feature cards, pricing tiers (Free/Pro/Enterprise), testimonials, and a CTA waitlist form.",
        "Make a luxury watch e-commerce product page with a full-screen image viewer, 360° rotation hint, color variants, size guide, add-to-cart with animation, and related products.",
        "Create a personal blog with a minimal Japanese-inspired aesthetic, article cards with reading time, dark/light mode toggle, featured posts hero, and newsletter signup.",
        "Build an interactive music visualizer with Web Audio API that reacts to a built-in audio oscillator. Add frequency bars, a waveform display, and neon color controls.",
        "Create a playable Tetris game with smooth animations, score tracking, level progression, next-piece preview, and a retro pixel aesthetic with neon colors.",
        "Build a restaurant website for 'Sakura' — a Japanese fine dining spot. Include an animated hero with floating cherry blossoms, menu with categories, reservation modal, and gallery.",
        "Create a cryptocurrency dashboard with Chart.js showing BTC/ETH/SOL price charts, portfolio tracker, dark theme, animated price tickers, and a clean card-based layout.",
    ]

    cols = st.columns(2)
    for i, prompt in enumerate(examples):
        with cols[i % 2]:
            short = prompt[:70] + "…"
            if st.button(f"▶ {short}", key=f"ex_{i}", use_container_width=True):
                full_msg = prompt + (
                    f"\n\n[Guitar Vibe: {st.session_state.guitar_vibe['vibe']}]"
                    if st.session_state.guitar_vibe else ""
                )
                project["messages"].append({
                    "role": "user",
                    "content": full_msg,
                    "timestamp": datetime.datetime.now().isoformat(),
                })
                with st.spinner(f"🤖 {get_model_display_name()} is building your website… (may take 30–90s)"):
                    try:
                        reply = call_ai(project, full_msg)
                        project["messages"].append({
                            "role": "assistant",
                            "content": reply,
                            "timestamp": datetime.datetime.now().isoformat(),
                        })
                        html = extract_html(reply)
                        if html:
                            project["html"] = html
                        save_project(project)
                        st.session_state.project = project
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {e}")
                        project["messages"].pop()
