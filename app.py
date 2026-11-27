import base64, io, json, os, re, uuid, contextlib
import streamlit as st
import streamlit.components.v1 as components
from openai import OpenAI
from duckduckgo_search import DDGS

st.set_page_config(page_title="metror.ai â€¢ Quantum OS", page_icon="logo.jpg", layout="wide")
st.markdown("""<style>
.stApp { background: radial-gradient(circle at 50% 10%, #0d1b3e 0%, #050811 65%, #020308 100%); color: #e0f2fe; }
[data-testid="stSidebar"] { background: linear-gradient(180deg, #070d1f 0%, #040711 100%); border-right: 1px solid rgba(0,240,255,0.25); }
[data-testid="stSidebar"] label, [data-testid="stSidebar"] p, [data-testid="stSidebar"] span { color: #e0f2fe !important; }
.stButton>button { background: linear-gradient(90deg, rgba(0,240,255,0.12), rgba(139,92,246,0.18)); border: 1px solid rgba(0,240,255,0.45); color: #7dd3fc; border-radius: 10px; }
.hud-bar { display: flex; justify-content: space-between; padding: 8px 18px; margin-bottom: 14px; background: rgba(10,20,45,0.65); border: 1px solid rgba(0,240,255,0.35); border-radius: 12px; font-family: monospace; font-size: 13px; color: #38bdf8; }
.glow-title { font-size: 42px; font-weight: 800; background: linear-gradient(90deg, #00f0ff, #a855f7, #38bdf8); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
</style>""", unsafe_allow_html=True)

client = OpenAI(api_key="HIDDEN", base_url="https://openrouter.ai")
DB = "metror_sessions.json"
SWARM = [("ðŸ”¬ Llama-3.3", "meta-llama/llama-3.3-70b-instruct:free"), ("ðŸš€ Gemma-3", "google/gemma-3-27b-it:free"), ("ðŸ›¡ï¸ Mistral", "mistralai/mistral-small-3.1-24b-instruct:free")]

def load_db(): return json.load(open(DB, encoding="utf-8")) if os.path.exists(DB) else {}
def save_db(d): json.dump(d, open(DB, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

if "sessions" not in st.session_state: st.session_state.sessions = load_db()
if "cid" not in st.session_state or st.session_state.cid not in st.session_state.sessions:
    cid = str(uuid.uuid4())[:8]
    st.session_state.sessions[cid] = {"title": "New Mission", "messages": [], "artifact": None}
    st.session_state.cid = cid
chat = st.session_state.sessions[st.session_state.cid]

with st.sidebar:
    st.image("logo.jpg", width=65)
    st.markdown("### ðŸ›¸ metror.ai")
    st.caption("Powered by Metror Intelligence")
    if st.button("âš¡ Initialize New Mission", use_container_width=True):
        cid = str(uuid.uuid4())[:8]
        st.session_state.sessions[cid] = {"title": "New Mission", "messages": [], "artifact": None}
        st.session_state.cid = cid
        save_db(st.session_state.sessions)
        st.rerun()
    engine = st.selectbox("ðŸ§  Quantum Core Engine", ["openrouter/free", "openrouter/auto", "deepseek/deepseek-v4.1-flash", "deepseek/deepseek-v4-pro", "moonshotai/kimi-k2.5", "anthropic/claude-opus-4.7", "openai/gpt-5.5"])
    up = st.file_uploader("ðŸ“¡ Upload Data Crystal / Image", type=["txt","py","js","html","css","md","csv","json","png","jpg","jpeg"])
    studio_on = st.toggle("ðŸŽ¨ Hologram Studio", value=True)
    judge_on = st.toggle("âš–ï¸ Neural Judge (Auto-Verify)", value=False)
    voice_out = st.toggle("ðŸ”Š J.A.R.V.I.S. Voice Reply", value=True)
    if st.toggle("ðŸ–ï¸ Holo-Gesture & Voice Deck", value=True):
        components.html("""<div style="background:#070d1f;border:1px solid #00f0ff55;border-radius:10px;padding:8px;color:#38bdf8;font-family:monospace;font-size:11px;text-align:center;">
        <video id="cam" width="100%" height="105" autoplay playsinline style="border-radius:8px;transform:scaleX(-1);background:#000;"></video>
        <div id="gstat" style="margin:5px 0;">ðŸ–ï¸ Ready: Cam or Mic</div>
        <button onclick="startHolo()" style="background:#00f0ff22;color:#00f0ff;border:1px solid #00f0ff;border-radius:6px;padding:4px 7px;cursor:pointer;">ðŸ–ï¸ Air-Gesture</button>
        <button onclick="startMic()" style="background:#a855f722;color:#e9d5ff;border:1px solid #a855f7;border-radius:6px;padding:4px 7px;cursor:pointer;">ðŸŽ™ï¸ Speak</button></div>
        <script src="https://jsdelivr.net"></script><script>
        function sendToChat(t){const b=window.parent.document.querySelector('textarea[data-testid="stChatInputTextArea"]');if(b){Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype,'value').set.call(b,t);b.dispatchEvent(new Event('input',{bubbles:true}));setTimeout(()=>{const s=window.parent.document.querySelector('button[data-testid="stChatInputSubmitButton"]');if(s)s.click();},150);}}
        function startMic(){const SR=window.SpeechRecognition||window.webkitSpeechRecognition;if(!SR){document.getElementById('gstat').innerText='âŒ Mic unsupported';return;}const r=new SR();document.getElementById('gstat').innerText='ðŸŽ™ï¸ Listening...';r.onresult=e=>{const t=e.results[0][0].transcript;document.getElementById('gstat').innerText='ðŸ—£ï¸ '+t;sendToChat(t);};r.start();}
        let cool=0;async function startHolo(){const v=document.getElementById('cam');v.srcObject=await navigator.mediaDevices.getUserMedia({video:true});const h=new Hands({locateFile:f=>https://jsdelivr.net{f}});h.setOptions({maxNumHands:1,modelComplexity:0,minDetectionConfidence:0.65});h.onResults(res=>{if(!res.multiHandLandmarks||!res.multiHandLandmarks.length)return;const lm=res.multiHandLandmarks[0];const up=[8,12,16,20].filter(i=>lm[i].y<lm[i-2].y).length;const now=Date.now();if(up===4){document.getElementById('gstat').innerText='ðŸ–ï¸ OPEN PALM â†’ Voice';if(now-cool>4000){cool=now;startMic();}}else if(up===2){document.getElementById('gstat').innerText='âœŒï¸ PEACE â†’ Fusion';}else if(up===0){document.getElementById('gstat').innerText='âœŠ FIST â†’ Standby';}});setInterval(async()=>{if(v.readyState>=2)await h.send({image:v});},350);}
        </script>""", height=190)
    st.divider()
    for sid, sdata in list(reversed(list(st.session_state.sessions.items()))):
        c1, c2 = st.columns([4, 1])
        if c1.button(f"ðŸ’  {sdata['title'][:16]}", key=f"s_{sid}", use_container_width=True): st.session_state.cid = sid; st.rerun()
        if c2.button("âœ•", key=f"d_{sid}"): del st.session_state.sessions[sid]; save_db(st.session_state.sessions); st.rerun()

st.markdown(f'<div class="hud-bar"><span>ðŸŸ¢ SYSTEM: ONLINE</span><span>ðŸ§  CORE: {engine.upper()}</span><span>ðŸ›¸ OS: METROR QUANTUM v5.0</span><span>ðŸ›¡ï¸ SHIELD: ACTIVE</span></div>', unsafe_allow_html=True)

if not chat["messages"]:
    _, mid, _ = st.columns([1, 2, 1])
    with mid:
        st.image("logo.jpg", width=95)
        st.markdown('<div class="glow-title">metror.ai</div>', unsafe_allow_html=True)
        st.caption("Powered by Metror Intelligence â€¢ Voice & Gesture Quantum OS")

chat_col, studio_col = st.columns([1.15, 1]) if (studio_on and chat.get("artifact")) else (st.container(), None)

components.html('<script>(function(){const d=window.parent.document;if(d.getElementById("metror-dock"))d.getElementById("metror-dock").remove();if(!window.parent.Tesseract){const s=d.createElement("script");s.src="https://jsdelivr.net";d.head.appendChild(s);}const st=d.createElement("style");st.innerHTML="#metror-dock{position:fixed;bottom:92px;right:28px;z-index:999999;display:flex;align-items:center;gap:10px;background:rgba(15,23,42,.95);border:1px solid #38bdf8;border-radius:50px;padding:8px 16px;box-shadow:0 0 22px rgba(56,189,248,.45);font-family:sans-serif;color:#e2e8f0}#metror-lang{background:transparent;color:#38bdf8;border:none;font-size:13px;font-weight:bold;outline:none;cursor:pointer}#metror-lang option{background:#0f172a;color:#e2e8f0}.m-btn{background:linear-gradient(135deg,#0284c7,#38bdf8);border:none;border-radius:50%;width:40px;height:40px;color:#fff;font-size:18px;cursor:pointer}.listening{background:linear-gradient(135deg,#dc2626,#f87171)!important}#m-stat{font-size:12px;max-width:160px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;color:#94a3b8}";d.head.appendChild(st);const box=d.createElement("div");box.id="metror-dock";box.innerHTML=\'<select id="metror-lang"><option value="auto">ðŸŒ Auto</option><option value="en-US">EN</option><option value="hi-IN">HI</option><option value="bn-IN">BN</option><option value="ta-IN">TA</option><option value="te-IN">TE</option><option value="mr-IN">MR</option><option value="ur-PK">UR</option><option value="ar-SA">AR</option><option value="es-ES">ES</option><option value="pt-BR">PT</option><option value="fr-FR">FR</option><option value="de-DE">DE</option><option value="ru-RU">RU</option><option value="zh-CN">ZH</option><option value="ja-JP">JA</option><option value="ko-KR">KO</option><option value="id-ID">ID</option><option value="tr-TR">TR</option><option value="fa-IR">FA</option><option value="sw-KE">SW</option></select><span id="m-stat">Voice or Scan</span><input type="file" id="m-cam" accept="image/*" capture="environment" style="display:none"/><button id="m-scan" class="m-btn">ðŸ“·</button><button id="m-mic" class="m-btn">ðŸŽ™ï¸</button>\';d.body.appendChild(box);const stat=d.getElementById("m-stat"),lang=d.getElementById("metror-lang"),mic=d.getElementById("m-mic"),scan=d.getElementById("m-scan"),cam=d.getElementById("m-cam");function inj(t){const b=d.querySelector("textarea[data-testid=stChatInputTextArea],textarea");if(b){Object.getOwnPropertyDescriptor(window.parent.HTMLTextAreaElement.prototype,"value").set.call(b,t);b.dispatchEvent(new Event("input",{bubbles:true}));b.focus();}}const SR=window.parent.SpeechRecognition||window.parent.webkitSpeechRecognition;if(SR){const r=new SR();r.interimResults=true;mic.onclick=()=>{r.lang=lang.value==="auto"?(navigator.language||"en-US"):lang.value;r.start();};r.onstart=()=>{mic.classList.add("listening");stat.innerText="Listening...";};r.onresult=e=>{const t=Array.from(e.results).map(x=>x[0].transcript).join("");stat.innerText=t;if(e.results[e.results.length-1].isFinal)inj(t);};r.onend=()=>mic.classList.remove("listening");}scan.onclick=()=>cam.click();cam.onchange=async e=>{const f=e.target.files[0];if(!f)return;stat.innerText="Scanning...";const w=await window.parent.Tesseract.createWorker("eng");const res=await w.recognize(f);await w.terminate();stat.innerText="Done!";inj("[Scanned]: "+res.data.text.trim());};})();</script>', height=0)

if studio_col is not None and chat.get("artifact"):
    with studio_col:
        st.markdown("### ðŸŽ¨ Hologram Studio â€¢ Live Sandbox")
        st.download_button("â¬‡ï¸ Download Quantum Artifact", data=chat["artifact"], file_name="metror_artifact.html", mime="text/html", use_container_width=True)
        components.html(chat["artifact"], height=520, scrolling=True)

with chat_col:
    for m in chat["messages"]:
        with st.chat_message(m["role"]):
            content = m["content"]
            think_match = re.search(r"<think>(.*?)</think>", content, flags=re.DOTALL)
            if think_match:
                with st.expander("ðŸ§  Quantum DeepThink Reasoning Trace"):
                    st.markdown(think_match.group(1).strip())
                st.markdown(re.sub(r"<think>.*?</think>", "", content, flags=re.DOTALL).strip())
            else:
                st.markdown(content)

    q1, q2, q3 = st.columns([1.2, 1.2, 2.6])
    deep_think = q1.toggle("ðŸ§  DeepThink", value=True)
    web_search = q2.toggle("ðŸŒ Live Search", value=True)
    q3.caption("âš¡ Multi-Model Swarm + Vision + OCR Active")

    prompt = st.chat_input("Speak, scan, or command metror.ai Quantum OS...")
    if prompt:
        file_context = ""
        image_data_url = None
        if up is not None:
            if up.type.startswith("image/"):
                b64 = base64.b64encode(up.getvalue()).decode("utf-8")
                image_data_url = f"data:{up.type};base64,{b64}"
            else:
                raw_text = up.getvalue().decode("utf-8", errors="ignore")[:12000]
                file_context = f"\n\n[Attached Data Crystal: {up.name}]\n{raw_text}"

        search_context = ""
        if web_search:
            try:
                results = list(DDGS().text(prompt, max_results=4))
                if results:
                    snippets = "\n".join([f"- {r['title']}: {r['body']} ({r['href']})" for r in results])
                    search_context = f"\n\n[Live Global Web Intel]\n{snippets}"
            except Exception:
                pass

        sys_prompt = "You are metror.ai Quantum OS, an advanced multi-model intelligence engine. Provide clear, structured, accurate answers. If generating web apps, dashboards, or visual demos, output a complete, self-contained HTML block wrapped in html ... ."
        if deep_think:
            sys_prompt += " Before answering, output your step-by-step analytical reasoning inside <think>...</think> tags."

        full_user_text = prompt + file_context + search_context
        chat["messages"].append({"role": "user", "content": prompt})
        if chat["title"] == "New Mission":
            chat["title"] = prompt[:24]

        api_messages = [{"role": "system", "content": sys_prompt}]
        for prev in chat["messages"][:-1]:
            api_messages.append({"role": prev["role"], "content": prev["content"]})

        if image_data_url:
            api_messages.append({"role": "user", "content": [{"type": "text", "text": full_user_text}, {"type": "image_url", "image_url": {"url": image_data_url}}]})
        else:
            api_messages.append({"role": "user", "content": full_user_text})

        with st.spinner("âš¡ Synthesizing across Quantum Core..."):
            res = client.chat.completions.create(model=engine, messages=api_messages)
            reply = res.choices[0].message.content

            if judge_on:
                swarm_notes = []
                for s_name, s_model in SWARM:
                    try:
                        s_res = client.chat.completions.create(model=s_model, messages=[{"role": "user", "content": f"Briefly verify or add key insight for: {prompt}"}], max_tokens=220)
                        swarm_notes.append(f"*{s_name}:* {s_res.choices[0].message.content.strip()}")
                    except Exception:
                        pass
                if swarm_notes:
                    reply += "\n\n---\n### âš–ï¸ Neural Judge â€¢ Swarm Verification\n" + "\n\n".join(swarm_notes)

            html_match = re.search(r"html(.*?)", reply, flags=re.DOTALL | re.IGNORECASE)
            if html_match:
                chat["artifact"] = html_match.group(1).strip()

            chat["messages"].append({"role": "assistant", "content": reply})
            save_db(st.session_state.sessions)

            if voice_out:
                spoken_text = re.sub(r"<think>.*?</think>|.*?", "", reply, flags=re.DOTALL)
                spoken_clean = re.sub(r'["\'\n\r#*`]', " ", spoken_text)[:350]
                components.html(f"""<script>window.parent.speechSynthesis.cancel();const u=new SpeechSynthesisUtterance("{spoken_clean}");u.rate=1.05;window.parent.speechSynthesis.speak(u);</script>""", height=0)

        st.rerun()
