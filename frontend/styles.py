import streamlit as st

# Shared palette: each score dimension keeps one colour everywhere in the app.
PALETTE = {
    "Skills": "#8B5CF6",       # violet
    "Experience": "#22D3EE",   # cyan
    "Education": "#FBBF24",    # amber
    "Keywords": "#F472B6",     # pink
}


def apply_styles():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=DM+Sans:wght@400;500;600;700&display=swap');

    :root {
      --ink:#070A14; --surface:#0F1426; --surface-2:#151B33; --line:rgba(255,255,255,.09);
      --text:#F3F5FF; --muted:#A3ADCB;
      --violet:#8B5CF6; --pink:#F472B6; --cyan:#22D3EE; --amber:#FBBF24;
      --emerald:#34D399; --blue:#60A5FA; --rose:#FB7185;
      --grad:linear-gradient(100deg,#8B5CF6 0%,#EC4899 55%,#F59E0B 100%);
      --grad-cool:linear-gradient(100deg,#22D3EE,#8B5CF6);
    }


    /* sidebar: top (header) and bottom spacing only */
    [data-testid="stSidebarHeader"] { height:1rem; padding:.2rem 1rem 0; margin-bottom:0; }  /* default header is ~3.75rem tall */
    [data-testid="stSidebarUserContent"] { padding-top:0 !important; padding-bottom:.2rem !important; }
    [data-testid="stSidebar"] [data-testid="stSidebarContent"] { padding-bottom:0; }



    /* ---------- base ---------- */
    html, body, [data-testid="stAppViewContainer"], .stApp {
      font-family:'DM Sans',sans-serif; color:var(--text);
      background:
        radial-gradient(900px 500px at 8% -10%, rgba(139,92,246,.30), transparent 60%),
        radial-gradient(800px 500px at 100% 0%, rgba(34,211,238,.18), transparent 60%),
        radial-gradient(900px 600px at 70% 110%, rgba(244,114,182,.16), transparent 60%),
        var(--ink);
      background-attachment:fixed;
    }
    [data-testid="stHeader"] { background:transparent; }
    .block-container { max-width:1320px; padding-top:2.2rem; padding-bottom:4rem; }
    h1,h2,h3,h4 { font-family:'Bricolage Grotesque',sans-serif !important; color:var(--text); letter-spacing:-.02em; }
    p, label, .stCaption, [data-testid="stCaptionContainer"] { color:var(--muted); }
    a { color:var(--cyan); }
    ::selection { background:rgba(139,92,246,.45); }

    /* ---------- sidebar ---------- */
    [data-testid="stSidebar"] {
      background:linear-gradient(180deg,#0E1330 0%,#0A0E22 100%);
      border-right:1px solid var(--line);
    }
    [data-testid="stSidebar"] * { color:#E9ECFA; }
    [data-testid="stSidebar"] .stButton>button {
      background:rgba(255,255,255,.04); border:1px solid var(--line); color:#E9ECFA;
      justify-content:flex-start; box-shadow:none;
    }
    [data-testid="stSidebar"] .stButton>button:hover:not(:disabled) {
      background:rgba(139,92,246,.18); border-color:rgba(139,92,246,.55); color:#fff;
    }
    [data-testid="stSidebar"] .stButton>button:disabled { opacity:.35; }
    .brand { display:flex; align-items:center; gap:10px; font:800 24px 'Bricolage Grotesque'; letter-spacing:-.04em; margin:6px 0 2px; }
    .brand-mark {
      display:inline-grid; place-items:center; width:34px; height:34px; border-radius:11px;
      background:var(--grad); color:#fff !important; font-size:18px; box-shadow:0 6px 22px rgba(236,72,153,.35);
    }
    .brand-accent { background:var(--grad); -webkit-background-clip:text; background-clip:text; color:transparent !important; }
    .user-pill {
      display:flex; align-items:center; gap:10px; padding:10px 12px; margin:6px 0 10px;
      background:rgba(255,255,255,.04); border:1px solid var(--line); border-radius:14px;
    }
    .user-pill .avatar {
      width:34px; height:34px; border-radius:50%; display:grid; place-items:center;
      background:var(--grad-cool); color:#06101F !important; font-weight:800;
    }
    .user-pill small { display:block; color:var(--muted) !important; font-size:11px; }
    .user-pill b { font-size:14px; }
    .nav-label { color:#7F8AAE !important; font-size:11px; font-weight:700; letter-spacing:.14em; margin:4px 0 8px; }

    /* ---------- typography blocks ---------- */
    .eyebrow, .section-kicker {
      display:inline-flex; align-items:center; gap:8px; color:#C9CFEA; font-size:12px; font-weight:600;
      letter-spacing:.04em; margin-bottom:12px; padding:5px 12px; border-radius:999px;
      background:rgba(139,92,246,.14); border:1px solid rgba(139,92,246,.35);
    }
    .section-kicker { margin:18px 0 10px; }
    .section-kicker.violet { background:rgba(139,92,246,.14); border-color:rgba(139,92,246,.4); }
    .section-kicker.cyan   { background:rgba(34,211,238,.12); border-color:rgba(34,211,238,.4); }
    .section-kicker.amber  { background:rgba(251,191,36,.12); border-color:rgba(251,191,36,.4); }
    .section-kicker.pink   { background:rgba(244,114,182,.12); border-color:rgba(244,114,182,.4); }
    .section-kicker.emerald{ background:rgba(52,211,153,.12); border-color:rgba(52,211,153,.4); }
    .hero-title { font-size:clamp(44px,6vw,76px); line-height:1.02; letter-spacing:-.045em; margin:0 0 6px; font-weight:800; }
    .hero-title span, .page-title span { background:var(--grad); -webkit-background-clip:text; background-clip:text; color:transparent; }
    .hero-subtitle, .muted { color:var(--muted); font-size:17px; max-width:640px; line-height:1.6; }
    .page-title { font-size:clamp(36px,5vw,56px); letter-spacing:-.04em; margin:0 0 8px; font-weight:800; }

    /* ---------- login hero ---------- */
    .feature-panel {
      position:relative; overflow:hidden; min-height:420px; padding:42px; border-radius:28px;
      border:1px solid rgba(255,255,255,.12);
      background:
        radial-gradient(circle at 90% 0%, rgba(236,72,153,.35), transparent 45%),
        radial-gradient(circle at 0% 100%, rgba(34,211,238,.28), transparent 45%),
        linear-gradient(145deg,#1B1F4A,#10142E);
      box-shadow:0 30px 90px rgba(80,50,200,.28);
    }
    .feature-icon {
      width:54px; height:54px; border-radius:16px; display:grid; place-items:center; font-size:26px; color:#fff;
      background:var(--grad); box-shadow:0 10px 30px rgba(236,72,153,.4);
    }
    .feature-panel h2 { font-size:40px; line-height:1.08; margin:22px 0 12px; }
    .feature-panel p { max-width:420px; line-height:1.7; color:#C3CAE6; }
    .feature-stats { display:flex; gap:14px; margin-top:38px; flex-wrap:wrap; }
    .feature-stats div { flex:1; min-width:96px; padding:14px 16px; border-radius:16px; background:rgba(255,255,255,.07); border:1px solid rgba(255,255,255,.1); }
    .feature-stats div:nth-child(1) b { color:var(--violet); }
    .feature-stats div:nth-child(2) b { color:var(--cyan); }
    .feature-stats div:nth-child(3) b { color:var(--amber); }
    .feature-stats b { display:block; font:800 24px 'Bricolage Grotesque'; }
    .feature-stats small { color:#B5BEDD; }

    /* ---------- inputs ---------- */
    div[data-testid="stForm"] { background:rgba(15,20,38,.85); border:1px solid var(--line) !important; border-radius:22px; padding:26px; backdrop-filter:blur(8px); }
    .stTextInput input, .stTextArea textarea {
      background:#0B1022 !important; color:var(--text) !important;
      border:1px solid rgba(255,255,255,.14) !important; border-radius:12px !important;
    }
    .stTextInput input:focus, .stTextArea textarea:focus {
      border-color:var(--violet) !important; box-shadow:0 0 0 3px rgba(139,92,246,.28) !important;
    }
    [data-testid="stTabs"] [role="tablist"] { gap:6px; border-bottom:1px solid var(--line); }
    [data-testid="stTabs"] button[role="tab"] { border-radius:10px 10px 0 0; font-weight:600; color:var(--muted); }
    [data-testid="stTabs"] button[aria-selected="true"] { color:#fff; }
    [data-testid="stTabs"] [data-baseweb="tab-highlight"] { background:var(--grad) !important; height:3px; }

    [data-testid="stFileUploader"] section {
      background:rgba(15,20,38,.8); border:1.5px dashed rgba(139,92,246,.55); border-radius:18px; padding:20px;
      transition:border-color .2s, background .2s;
    }
    [data-testid="stFileUploader"] section:hover { border-color:var(--cyan); background:rgba(34,211,238,.06); }

    /* ---------- buttons ---------- */
    .stButton>button, .stDownloadButton>button, .stFormSubmitButton>button {
      border-radius:13px; min-height:46px; font-weight:700; color:#fff;
      border:1px solid rgba(255,255,255,.14); background:rgba(255,255,255,.06);
      transition:transform .18s ease, box-shadow .18s ease, border-color .18s ease;
    }
    .stButton>button[kind="primary"], .stFormSubmitButton>button[kind="primary"], .stFormSubmitButton>button[kind="primaryFormSubmit"],
    [data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"], .stDownloadButton>button {
      background:var(--grad) !important; border:none !important; color:#fff !important;
      box-shadow:0 10px 30px rgba(236,72,153,.28);
    }
    .stButton>button:hover:not(:disabled), .stDownloadButton>button:hover, .stFormSubmitButton>button:hover {
      transform:translateY(-1px); box-shadow:0 12px 34px rgba(139,92,246,.4); border-color:rgba(255,255,255,.35);
    }
    .stButton>button:focus-visible, .stDownloadButton>button:focus-visible { outline:3px solid var(--cyan); outline-offset:2px; }
    .stButton>button:disabled { opacity:.4; }

    /* ---------- workspace chips & metrics ---------- */
    [data-testid="stMetric"] { background:var(--surface); border:1px solid var(--line); padding:16px 18px; border-radius:16px; }
    .file-chip {
      display:flex; align-items:center; justify-content:space-between; gap:10px; margin:10px 0 20px; padding:13px 16px;
      background:rgba(52,211,153,.08); border:1px solid rgba(52,211,153,.35); border-radius:14px; color:#D8FFF0;
    }
    .file-chip span { color:#7FE3BE; font-size:12px; font-weight:600; }
    .mini-metric {
      position:relative; overflow:hidden; background:var(--surface); border:1px solid var(--line);
      padding:16px 18px 16px 22px; border-radius:16px; margin:8px 0 18px;
    }
    .mini-metric::before { content:""; position:absolute; left:0; top:0; bottom:0; width:5px; background:var(--c,#8B5CF6); }
    .mini-metric small { display:block; color:#9EA9C8; font-size:11px; font-weight:700; letter-spacing:.1em; }
    .mini-metric strong { display:block; font:800 28px 'Bricolage Grotesque'; margin-top:4px; color:var(--c,#fff); }

    /* ---------- analysis ---------- */
    .score-banner {
      display:flex; justify-content:space-between; align-items:center; gap:24px; flex-wrap:wrap;
      padding:28px 32px; border-radius:24px; margin:22px 0 14px;
      border:1px solid color-mix(in srgb, var(--tone) 55%, transparent);
      background:
        radial-gradient(circle at 85% 15%, color-mix(in srgb, var(--tone) 32%, transparent), transparent 45%),
        var(--surface);
      box-shadow:0 20px 60px color-mix(in srgb, var(--tone) 18%, transparent);
    }
    .score-banner small { color:#B2BCDA; letter-spacing:.12em; font-size:11px; font-weight:700; }
    .big-score { font:800 72px 'Bricolage Grotesque'; line-height:1.05; color:var(--tone); letter-spacing:-.04em; }
    .big-score span { font-size:22px; color:#8E99B8; font-weight:600; letter-spacing:0; }
    .verdict { border-left:1px solid var(--line); padding-left:30px; min-width:260px; }
    .verdict h2 { margin:6px 0; font-size:30px; color:var(--tone); }
    .verdict p { margin:0; font-size:13px; }
    .score-track { height:10px; border-radius:999px; background:rgba(255,255,255,.08); overflow:hidden; margin:0 0 26px; }
    .score-track i { display:block; height:100%; border-radius:999px; background:linear-gradient(90deg,#8B5CF6,#22D3EE,var(--tone)); }

    .dim-card {
      background:var(--surface); border:1px solid var(--line); border-top:4px solid var(--c);
      border-radius:18px; padding:6px 6px 0;
    }

    .skill-good, .skill-missing {
      display:inline-block; margin:4px 6px 4px 0; padding:7px 13px; border-radius:999px; font-size:13px; font-weight:600;
    }
    .skill-good { color:#6EF0C2; background:rgba(52,211,153,.13); border:1px solid rgba(52,211,153,.4); }
    .skill-missing { color:#FFC46B; background:rgba(251,191,36,.11); border:1px solid rgba(251,191,36,.4); }
    .skill-box {
      background:var(--surface); border:1px solid var(--line); border-radius:18px; padding:18px 20px; min-height:110px;
    }
    .skill-count { float:right; font:800 20px 'Bricolage Grotesque'; }

    .optimization-panel {
      background:linear-gradient(120deg,rgba(139,92,246,.16),rgba(34,211,238,.10)); border:1px solid rgba(139,92,246,.4);
      padding:18px 22px; border-radius:16px; margin:18px 0; color:#D5DAF0;
    }
    .opt-body { background:var(--surface); border:1px solid var(--line); border-radius:18px; padding:8px 26px 18px; margin-bottom:18px; }
    .opt-body h1, .opt-body h2, .opt-body h3 { color:var(--cyan); }

    /* ---------- misc widgets ---------- */
    hr { border-color:var(--line) !important; }
    [data-testid="stProgress"] > div > div > div { background:var(--grad) !important; }
    [data-testid="stStatusWidget"], [data-testid="stStatus"] { background:var(--surface); border-radius:14px; border-color:var(--line); }
    [data-testid="stAlert"] { border-radius:14px; }
    [data-testid="stExpander"] { background:rgba(15,20,38,.7); border:1px solid var(--line); border-radius:14px; }

    @media (max-width:760px) {
      .feature-panel { padding:28px; min-height:0; }
      .verdict { border-left:none; padding-left:0; border-top:1px solid var(--line); padding-top:16px; min-width:0; }
      .big-score { font-size:58px; }
    }
    @media (prefers-reduced-motion:reduce) { * { transition:none !important; } }
    </style>
    """, unsafe_allow_html=True)
