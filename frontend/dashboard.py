import html
import streamlit as st
import plotly.graph_objects as go

DIMENSIONS = [
    ("Skills_match_score", "Skills", "Skills match", "#8B5CF6", "violet"),
    ("Experience_match_score", "Experience", "Experience match", "#22D3EE", "cyan"),
    ("Education_match_score", "Education", "Education match", "#FBBF24", "amber"),
    ("Keyword_match_score", "Keywords", "Keyword match", "#F472B6", "pink"),
]

def _tone(score):
    if score >= 80: return "#34D399"
    if score >= 65: return "#22D3EE"
    if score >= 45: return "#FBBF24"
    return "#FB7185"

def _hex_rgba(hex_color, alpha):
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return f"rgba({r},{g},{b},{alpha})"

def _score(value, label, color):
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=float(value or 0),
        number={"suffix": "%", "font": {"size": 36, "color": color}},
        title={"text": label, "font": {"size": 14, "color": "#C3CAE6"}},
        gauge={
            "axis": {"range": [0, 100], "visible": False},
            "bar": {"color": color, "thickness": 0.28},
            "bgcolor": "rgba(255,255,255,0.07)",
            "borderwidth": 0,
        },
    ))
    fig.update_layout(
        height=210, margin=dict(l=18, r=18, t=50, b=8),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font_color="#F3F5FF",
    )
    return fig

def _radar(values):
    labels = [d[1] for d in DIMENSIONS]
    fig = go.Figure(go.Scatterpolar(
        r=values + values[:1], theta=labels + labels[:1], fill="toself",
        line=dict(color="#A78BFA", width=3),
        fillcolor="rgba(139,92,246,.30)",
        marker=dict(size=9, color=[d[3] for d in DIMENSIONS] + [DIMENSIONS[0][3]]),
        hovertemplate="%{theta}: %{r:.1f}<extra></extra>",
    ))
    fig.update_layout(
        height=360, margin=dict(l=40, r=40, t=30, b=30), showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)",
        polar=dict(
            bgcolor="rgba(255,255,255,.03)",
            radialaxis=dict(range=[0, 100], gridcolor="rgba(255,255,255,.12)", tickfont=dict(color="#8E99B8", size=10)),
            angularaxis=dict(gridcolor="rgba(255,255,255,.12)", tickfont=dict(color="#E3E7F8", size=13)),
        ),
    )
    return fig

def _bars(values):
    fig = go.Figure(go.Bar(
        x=[d[1] for d in DIMENSIONS], y=values,
        marker=dict(color=[d[3] for d in DIMENSIONS], line=dict(width=0)),
        text=[f"{v:.1f}" for v in values], textposition="outside",
        textfont=dict(color="#F3F5FF", size=14),
        hovertemplate="%{x}: %{y:.1f}<extra></extra>",
    ))
    fig.update_layout(
        height=360, margin=dict(l=10, r=10, t=30, b=10), bargap=0.35,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font_color="#DDE2F5",
        yaxis=dict(range=[0, 112], gridcolor="rgba(255,255,255,.08)", title="Score", zeroline=False),
        xaxis=dict(title=""),
    )
    return fig

def _chips(items, css):
    return " ".join(f'<span class="{css}">{html.escape(str(x))}</span>' for x in items)

def render_analysis(data):
    score = float(data.get("ATS_Score", 0) or 0)
    verdict = html.escape(str(data.get("Verdict", "Not available")))
    tone = _tone(score)

    st.markdown('<div class="eyebrow">Analysis complete</div>', unsafe_allow_html=True)
    st.markdown('<h1 class="page-title">Match <span>intelligence</span></h1>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="score-banner" style="--tone:{tone}">'
        f'<div><small>OVERALL ATS SCORE</small><div class="big-score">{score:.1f}<span>/100</span></div></div>'
        f'<div class="verdict"><small>ASSESSMENT</small><h2>{verdict}</h2>'
        f'<p>Calculated using your selected scoring weights.</p></div></div>'
        f'<div class="score-track"><i style="width:{max(0, min(score, 100))}%"></i></div>',
        unsafe_allow_html=True,
    )

    cols = st.columns(4)
    values = []
    for col, (key, _short, label, color, _css) in zip(cols, DIMENSIONS):
        v = float(data.get(key, 0) or 0)
        values.append(v)
        with col:
            st.markdown(f'<div class="dim-card" style="--c:{color}">', unsafe_allow_html=True)
            st.plotly_chart(_score(v, label, color), use_container_width=True, config={"displayModeBar": False})
            st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("### Skill alignment")
    matched = data.get("Skills_Match") or []
    missing = data.get("Skills_Missing") or []
    a, b = st.columns(2, gap="large")
    with a:
        body = _chips(matched, "skill-good") if matched else '<span style="color:#8E99B8">No matched skills were returned.</span>'
        st.markdown(
            f'<div class="skill-box" style="border-top:4px solid #34D399">'
            f'<div class="section-kicker emerald" style="margin-top:0">✓ Matched skills</div>'
            f'<span class="skill-count" style="color:#34D399">{len(matched)}</span><br>{body}</div>',
            unsafe_allow_html=True)
    with b:
        body = _chips(missing, "skill-missing") if missing else '<span style="color:#8E99B8">No missing skills were returned.</span>'
        st.markdown(
            f'<div class="skill-box" style="border-top:4px solid #FBBF24">'
            f'<div class="section-kicker amber" style="margin-top:0">＋ Skills to develop</div>'
            f'<span class="skill-count" style="color:#FBBF24">{len(missing)}</span><br>{body}</div>',
            unsafe_allow_html=True)

    st.markdown("### Score breakdown")
    r1, r2 = st.columns(2, gap="large")
    with r1:
        st.plotly_chart(_radar(values), use_container_width=True, config={"displayModeBar": False})
    with r2:
        st.plotly_chart(_bars(values), use_container_width=True, config={"displayModeBar": False})

    with st.expander("View raw analysis response"):
        st.json(data)
