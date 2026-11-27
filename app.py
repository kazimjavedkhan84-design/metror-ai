import base64, io, json, os, re, uuid, urllib.parse
import streamlit as st
import streamlit.components.v1 as components
from openai import OpenAI
try:
    from ddgs import DDGS
except ImportError:
    from duckduckgo_search import DDGS

st.set_page_config(page_title="metror.ai • Quantum OS", page_icon="logo.jpg", layout="wide")
st.markdown("""<style>
.stApp { background: radial-gradient(circle at 50% 10%, #0d1b3e 0%, #050811 65%, #020308 100%); color: #e0f2fe; }
[data-testid="stSidebar"] { background: linear-gradient(180deg, #070d1f 0%, #040711 100%); border-right: 1px solid rgba(0,240,255,0.25); }
[data-testid="stSidebar"] label, [data-testid="stSidebar"] p, [data-testid="stSidebar"] span { color: #e0f2fe !important; }
.stButton>button { background: linear-gradient(90deg, rgba(0,240,255,0.12), rgba(139,92,246,0.18)); border: 1px solid rgba(0,240,255,0.45); color: #7dd3fc; border-radius: 10px; }
.hud-bar { display: flex; justify-content: space-between; padding: 8px 18px; margin-bottom: 14px; background: rgba(10,20,45,0.65); border: 1px solid rgba(0,240,255,0.35); border-radius: 12px; font-family: monospace; font-size: 13px; color: #38bdf8; }
.glow-title { font-size: 42px; font-weight: 800; background: linear-gradient(90deg, #00f0ff, #a855f7, #38bdf8); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
</style>""", unsafe_allow_html=True)

client = OpenAI(api_key=st.secrets["OPENROUTER_API_KEY"], base_url="https://openrouter.ai")
DB = "metror_sessions.json"
SWARM = [
    ("🔬 Llama-3.3", "meta-llama/llama-3.3-70b-instruct:free"),
    ("🚀 Gemma-3", "google/gemma-3-27b-it:free"),
    ("🛡️ Mistral", "mistralai/mistral-small-3.1-24b-instruct:free")
]

def load_db():
    return json.load(open(DB, encoding="utf-8")) if os.path.exists(DB) else {}

def save_db(d):
    json.dump(d, open(DB, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

if "sessions" not in st.session_state:
    st.session_state.sessions = load_db()
if "cid" not in st.session_state or st.session_state.cid not in st.session_state.sessions:
    cid = str(uuid.uuid4())[:8]
    st.session_state.sessions[cid] = {"title": "New Mission", "messages": [], "artifact": None}
    st.session_state.cid = cid
chat = st.session_state.sessions[st.session_state.cid]

with st.sidebar:
    st.image("logo.jpg", width=65)
    st.markdown("### 🛸 metror.ai")
    st.caption("Powered by Metror Intelligence")
    if st.button("⚡ Initialize New Mission", use_container_width=True):
        cid = str(uuid.uuid4())[:8]
        st.session_state.sessions[cid] = {"title": "New Mission", "messages": [], "artifact": None}
        st.session_state.cid = cid
        save_db(st.session_state.sessions)
        st.rerun()
    if chat["messages"]:
        export_md = f"# metror.ai Mission: {chat['title']}\n\n" + "\n\n".join(
            [f"### {m['role'].upper()}\n{m['content']}" for m in chat["messages"]]
        )
        st.download_button(
            "📥 Export Mission (.md)",
            data=export_md,
            file_name=f"metror_{st.session_state.cid}.md",
            mime="text/markdown",
            use_container_width=True
        )
    engine = st.selectbox(
        "🧠 Quantum Core Engine",
        [
            "openrouter/free",
            "openrouter/auto",
            "deepseek/deepseek-v4.1-flash",
            "deepseek/deepseek-v4-pro",
            "moonshotai/kimi-k2.5",
            "anthropic/claude-opus-4.7",
            "openai/gpt-5.5"
        ]
    )
    up = st.file_uploader("📡 Upload Data Crystal / Image", type=["txt", "py", "js", "html", "css", "md", "csv", "json", "png", "jpg", "jpeg"])
    studio_on = st.toggle("🎨 Hologram Studio", value=True)
    judge_on = st.toggle("⚖️ Neural Judge (Auto-Verify)", value=False)
    voice_out = st.toggle("🔊 J.A.R.V.I.S. Voice Reply", value=True)
    if st.toggle("🖐️ Holo-Gesture & Voice Deck", value=True):
        components.html("""<div style="background:#070d1f;border:1px solid #00f0ff55;border-radius:10px;padding:8px;color:#38bdf8;font-family:monospace;font-size:11px;text-align:center;">
        <video id="cam" width="100%" height="105" autoplay playsinline style="border-radius:8px;transform:scaleX(-1);background:#000;"></video>
        <div id="gstat" style="margin:5px 0;">🖐️ Ready: Cam or Mic</div>
        <button onclick="startHolo()" style="background:#00f0ff22;color:#00f0ff;border:1px solid #00f0ff;border-radius:6px;padding:4px 7px;cursor:pointer;">🖐️ Air-Gesture</button>
        <button onclick="startMic()" style="background:#a855f722;color:#e9d5ff;border:1px solid #a855f7;border-radius:6px;padding:4px 7px;cursor:pointer;">🎙️ Speak</button></div>
        <script src="https://jsdelivr.net"></script><script>
        function sendToChat(t){const b=window.parent.document.querySelector('textarea[data-testid="stChatInputTextArea"]');if(b){Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype,'value').set.call(b,t);b.dispatchEvent(new Event('input',{bubbles:true}));setTimeout(()=>{const s=window.parent.document.querySelector('button[data-testid="stChatInputSubmitButton"]');if(s)s.click();},150);}}
        function startMic(){const SR=window.SpeechRecognition||window.webkitSpeechRecognition;if(!SR){document.getElementById('gstat').innerText='❌ Mic unsupported';return;}const r=new SR();document.getElementById('gstat').innerText='🎙️ Listening...';r.onresult=e=>{const t=e.results[0][0].transcript;document.getElementById('gstat').innerText='🗣️ '+t;sendToChat(t);};r.start();}
        let cool=0;async function startHolo(){const v=document.getElementById('cam');v.srcObject=await navigator.mediaDevices.getUserMedia({video:true});const h=new Hands({locateFile:f=>https://jsdelivr.net{f}});h.setOptions({maxNumHands:1,modelComplexity:0,minDetectionConfidence:0.65});h.onResults(res=>{if(!res.multiHandLandmarks||!res.multiHandLandmarks.length)return;const lm=res.multiHandLandmarks[0];const up=[8,12,16,20].filter(i=>lm[i].y<lm[i-2].y).length;const now=Date.now();if(up===4){document.getElementById('gstat').innerText='🖐️ OPEN PALM → Voice';if(now-cool>4000){cool=now;startMic();}}else if(up===2){document.getElementById('gstat').innerText='✌️ PEACE → Fusion';}else if(up===0){document.getElementById('gstat').innerText='✊ FIST → Standby';}});setInterval(async()=>{if(v.readyState>=2)await h.send({image:v});},350);}
        </script>""", height=190)
    st.divider()
    for sid, sdata in list(reversed(list(st.session_state.sessions.items()))):
        c1, c2 = st.columns([4, 1])
        if c1.button(f"💠 {sdata['title'][:16]}", key=f"s_{sid}", use_container_width=True):
            st.session_state.cid = sid
            st.rerun()
        if c2.button("✕", key=f"d_{sid}"):
            del st.session_state.sessions[sid]
            save_db(st.session_state.sessions)
            st.rerun()

st.markdown(f'<div class="hud-bar"><span>🟢 SYSTEM: ONLINE</span><span>🧠 CORE: {engine.upper()}</span><span>🛸 OS: METROR QUANTUM v5.0</span><span>🛡️ SHIELD: ACTIVE</span></div>', unsafe_allow_html=True)

if not chat["messages"]:
    _, mid, _ = st.columns([1, 2, 1])
    with mid:
        st.image("logo.jpg", width=95)
        st.markdown('<div class="glow-title">metror.ai</div>', unsafe_allow_html=True)
        st.caption("Powered by Metror Intelligence • Voice & Gesture Quantum OS")

chat_col, studio_col = st.columns([1.15, 1]) if (studio_on and chat.get("artifact")) else (st.container(), None)
