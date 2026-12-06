import os

import requests
import streamlit as st

from api_client import APIClient, APIError
from styles import apply_styles, PALETTE
from dashboard import render_analysis
from optimization import render_optimization


# ---------------------------------------------------------
# Backend configuration
# ---------------------------------------------------------
# Docker Compose:
#   BACKEND_URL=http://backend:8000
#
# Local Windows development:
#   BACKEND_URL=http://127.0.0.1:8000
#

# The default below is for running Streamlit directly on
# Windows. Docker Compose should set BACKEND_URL explicitly.
BACKEND_URL = os.getenv(
    "BACKEND_URL",
    "http://127.0.0.1:8000",
).rstrip("/")


def check_backend_connection(base_url=None):
    """Check whether the configured FastAPI server is reachable."""
    base_url = (base_url or BACKEND_URL).rstrip("/")

    try:
        response = requests.get(f"{base_url}/docs", timeout=5)
        if response.status_code == 200:
            return True, f"Connected to FastAPI at {base_url}"

        return (
            False,
            f"FastAPI responded with HTTP {response.status_code} at {base_url}",
        )
    except requests.exceptions.RequestException as exc:
        return False, f"Cannot reach FastAPI at {base_url}: {exc}"


# ---------------------------------------------------------
# Streamlit page setup
# ---------------------------------------------------------
st.set_page_config(
    page_title="NexaATS | AI Resume Intelligence",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_styles()


DEFAULT_WEIGHTS = {
    "Skills": 50,
    "Experience": 25,
    "Education": 10,
    "Keywords": 15,
}


# ---------------------------------------------------------
# Session state
# ---------------------------------------------------------
def init_state():
    defaults = {
        "token": None,
        "user": None,
        "page": "Login",
        "resume_text": None,
        "job_description": None,
        "resume_name": None,
        "jd_name": None,
        "match_analysis": None,
        "optimization_result": None,
        "analysis_success": False,
        "parsing_success": False,
        "custom_api_key": "",
        "ats_weights": DEFAULT_WEIGHTS.copy(),

        # Use BACKEND_URL from the environment. In Docker this
        # should be http://backend:8000; locally it defaults
        # to http://127.0.0.1:8000.
        "api_base_url": BACKEND_URL,
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


init_state()


def client():
    """Create an API client using the currently configured URL and token."""
    return APIClient(
        st.session_state.api_base_url.rstrip("/"),
        st.session_state.token,
    )


def logout():
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    st.rerun()


# ---------------------------------------------------------
# Login and registration
# ---------------------------------------------------------
def login_page():
    st.markdown(
        '<div class="eyebrow">✦ NexaATS · Intelligent hiring</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<h1 class="hero-title">Find the <span>perfect match.</span></h1>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p class="hero-subtitle">AI-powered resume intelligence that turns applications into actionable insight.</p>',
        unsafe_allow_html=True,
    )

    left, right = st.columns([1.1, 0.9], gap="large")

    with left:
        st.markdown(
            '<div class="feature-panel">'
            '<div class="feature-icon">✦</div>'
            '<h2>Recruit smarter.<br>Move faster.</h2>'
            '<p>Evaluate role alignment, uncover skill gaps, and get practical '
            'resume improvements in one focused workspace.</p>'
            '<div class="feature-stats">'
            '<div><b>Upload</b><small>Resume + job</small></div>'
            '<div><b>Analyze</b><small>Weighted score</small></div>'
            '<div><b>Optimize</b><small>Better resume</small></div>'
            '</div></div>',
            unsafe_allow_html=True,
        )

    with right:
        # Apply a pending mode switch before creating the radio widget.
        if "next_auth_mode" in st.session_state:
            st.session_state.auth_mode = st.session_state.pop("next_auth_mode")

        st.session_state.setdefault("auth_mode", "Sign in")
        st.session_state.setdefault("reg_version", 0)

        mode = st.radio(
            "auth",
            ["Sign in", "Create account"],
            key="auth_mode",
            horizontal=True,
            label_visibility="collapsed",
        )

        flash = st.session_state.pop("flash_success", None)
        if flash:
            st.success(flash)

        if mode == "Sign in":
            with st.form("login_form"):
                username = st.text_input("Username", placeholder="Your username")
                password = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Your password",
                )
                submitted = st.form_submit_button(
                    "Sign in  →",
                    use_container_width=True,
                )

            if submitted:
                if not username or not password:
                    st.error("Enter your username and password.")
                else:
                    try:
                        result = APIClient(
                            st.session_state.api_base_url
                        ).login(username, password)

                        token = result.get("Token") or result.get("token")
                        if not token:
                            raise APIError(
                                "The API did not return a JWT token."
                            )

                        st.session_state.token = token
                        st.session_state.user = username
                        st.session_state.page = "Workspace"
                        st.rerun()

                    except APIError as exc:
                        st.error(str(exc))

        else:
            version = st.session_state.reg_version

            with st.form(f"register_form_{version}"):
                col1, col2 = st.columns(2)

                with col1:
                    full_name = st.text_input(
                        "Full name",
                        key=f"reg_name_{version}",
                    )

                with col2:
                    new_username = st.text_input(
                        "Username",
                        key=f"reg_user_{version}",
                    )

                email = st.text_input(
                    "Email address",
                    key=f"reg_email_{version}",
                )

                col3, col4 = st.columns(2)

                with col3:
                    new_password = st.text_input(
                        "Password",
                        type="password",
                        key=f"reg_pass_{version}",
                    )

                with col4:
                    confirm = st.text_input(
                        "Confirm password",
                        type="password",
                        key=f"reg_confirm_{version}",
                    )

                register = st.form_submit_button(
                    "Create account  →",
                    use_container_width=True,
                )

            if register:
                if not all(
                    [full_name, new_username, email, new_password]
                ):
                    st.error("Complete all fields.")
                elif new_password != confirm:
                    st.error("Passwords do not match.")
                else:
                    try:
                        APIClient(
                            st.session_state.api_base_url
                        ).register(
                            full_name,
                            new_username,
                            email,
                            new_password,
                        )

                        st.session_state.reg_version += 1
                        st.session_state.next_auth_mode = "Sign in"
                        st.session_state.flash_success = (
                            "Account created. Sign in with your new credentials."
                        )
                        st.rerun()

                    except APIError as exc:
                        st.error(str(exc))


# ---------------------------------------------------------
# Sidebar
# ---------------------------------------------------------
def render_sidebar():
    with st.sidebar:
        st.markdown(
            '<div class="brand">'
            '<span class="brand-mark">✦</span>'
            '<span>NEXA<span class="brand-accent">ATS</span></span>'
            '</div>',
            unsafe_allow_html=True,
        )

        st.caption("RESUME INTELLIGENCE PLATFORM")
        st.divider()

        user = st.session_state.user or "Guest"

        st.markdown(
            f'<div class="user-pill">'
            f'<div class="avatar">{user[:1].upper()}</div>'
            f'<div><small>Signed in as</small><b>{user}</b></div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        st.divider()
        st.markdown(
            '<div class="nav-label">WORKSPACE</div>',
            unsafe_allow_html=True,
        )

        if st.button("◈  Resume workspace", use_container_width=True):
            st.session_state.page = "Workspace"

        if st.button(
            "▤  Analysis results",
            use_container_width=True,
            disabled=not st.session_state.analysis_success,
        ):
            st.session_state.page = "Analysis"

        if st.button(
            "✧  Optimization",
            use_container_width=True,
            disabled=st.session_state.optimization_result is None,
        ):
            st.session_state.page = "Optimization"

        st.divider()

        with st.expander("⚙️ AI & scoring settings", expanded=False):
            st.markdown("**Gemini API key**")

            key_input = st.text_input(
                "Custom API key",
                type="password",
                value=st.session_state.custom_api_key,
                placeholder="Paste your Gemini API key",
                help=(
                    "Kept in this Streamlit session. Backend support is "
                    "required for it to affect LLM calls."
                ),
            )

            if st.button("Save API key", use_container_width=True):
                st.session_state.custom_api_key = key_input.strip()
                st.success("Key saved for this session.")

            st.caption(
                "The current backend does not yet consume a per-request key. "
                "See README for the small backend change required."
            )

            # This is the URL the APIClient actually uses.
            st.session_state.api_base_url = st.text_input(
                "FastAPI base URL",
                value=st.session_state.api_base_url,
                help=(
                    "Inside Docker: http://backend:8000 | "
                    "Running Streamlit directly on Windows: "
                    "http://127.0.0.1:8000"
                ),
            ).strip().rstrip("/")

            # Optional connection test for the URL currently in the sidebar.
            if st.button("Test backend connection", use_container_width=True):
                connected, message = check_backend_connection(
                    st.session_state.api_base_url
                )

                if connected:
                    st.success(message)
                else:
                    st.error(message)

            st.markdown("**ATS score weights**")

            weights = {}

            for label, default in DEFAULT_WEIGHTS.items():
                weights[label] = st.slider(
                    f"{label} match",
                    0,
                    100,
                    int(
                        st.session_state.ats_weights.get(label, default)
                    ),
                    key=f"weight_{label}",
                )

            total = sum(weights.values())
            st.metric("Total weight", f"{total}%")

            if total != 100:
                st.warning("Weights must add up to exactly 100%.")

            if st.button(
                "Save weights",
                use_container_width=True,
                disabled=total != 100,
            ):
                st.session_state.ats_weights = weights
                st.success("Scoring weights saved.")

            if st.button(
                "Reset default weights",
                use_container_width=True,
            ):
                st.session_state.ats_weights = DEFAULT_WEIGHTS.copy()

                for label, value in DEFAULT_WEIGHTS.items():
                    st.session_state[f"weight_{label}"] = value

                st.rerun()

        st.divider()

        if st.button("↪  Sign out", use_container_width=True):
            logout()


# ---------------------------------------------------------
# Resume analysis workspace
# ---------------------------------------------------------
def workspace():
    st.markdown(
        '<div class="eyebrow">Your workspace</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<h1 class="page-title">Resume <span>Analyzer</span></h1>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p class="muted">Upload a candidate resume and target job '
        'description to generate a structured match report.</p>',
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.markdown(
            '<div class="section-kicker violet">'
            'Step 1 · Candidate resume</div>',
            unsafe_allow_html=True,
        )

        resume = st.file_uploader(
            "Upload resume (PDF)",
            type=["pdf"],
            key="resume_upload",
        )

        if resume:
            st.markdown(
                f'<div class="file-chip">📄 &nbsp;{resume.name} '
                f'<span>{resume.size / 1024:.1f} KB</span></div>',
                unsafe_allow_html=True,
            )

    with col2:
        st.markdown(
            '<div class="section-kicker cyan">'
            'Step 2 · Job description</div>',
            unsafe_allow_html=True,
        )

        jd = st.file_uploader(
            "Upload job description (TXT)",
            type=["txt"],
            key="jd_upload",
        )

        if jd:
            st.markdown(
                f'<div class="file-chip">📝 &nbsp;{jd.name} '
                f'<span>{jd.size / 1024:.1f} KB</span></div>',
                unsafe_allow_html=True,
            )

    st.markdown(
        '<div class="section-kicker pink">Step 3 · Scoring weights</div>',
        unsafe_allow_html=True,
    )

    weights = st.session_state.ats_weights
    metric_cols = st.columns(4)

    for col, (label, value) in zip(metric_cols, weights.items()):
        with col:
            st.markdown(
                f'<div class="mini-metric" style="--c:{PALETTE[label]}">'
                f'<small>{label.upper()}</small>'
                f'<strong>{value}%</strong></div>',
                unsafe_allow_html=True,
            )

    ready = bool(
        resume
        and jd
        and sum(weights.values()) == 100
    )

    if not ready:
        st.info(
            "Upload both files and ensure your ATS weights total 100% to begin."
        )

    analyze = st.button(
        "✦  Analyze resume",
        type="primary",
        use_container_width=True,
        disabled=not ready,
    )

    if analyze:
        # A new document pair invalidates previous results.
        st.session_state.match_analysis = None
        st.session_state.optimization_result = None
        st.session_state.analysis_success = False
        st.session_state.parsing_success = False

        progress = st.progress(0)
        status_box = st.status(
            "Preparing your analysis…",
            expanded=True,
        )

        try:
            with status_box:
                status_box.write(
                    "Uploading documents and extracting text…"
                )

                result = client().upload_documents(
                    resume,
                    jd,
                    st.session_state.custom_api_key,
                )

                resume_text = result.get("resume_text")
                jd_text = result.get("job_description")

                if not resume_text or not jd_text:
                    raise APIError(
                        "Upload endpoint did not return resume_text "
                        "and job_description."
                    )

                st.session_state.resume_text = resume_text
                st.session_state.job_description = jd_text
                st.session_state.resume_name = resume.name
                st.session_state.jd_name = jd.name

                progress.progress(25)

                status_box.write("Parsing candidate information…")

                client().parse_resume(
                    resume_text,
                    jd_text,
                    st.session_state.custom_api_key,
                )

                st.session_state.parsing_success = True
                progress.progress(55)

                status_box.write("Calculating job-match scores…")

                analysis = client().analyze_resume(
                    resume_text,
                    jd_text,
                    st.session_state.ats_weights,
                    st.session_state.custom_api_key,
                )

                # Recalculate the displayed ATS score using selected weights.
                analysis = apply_weights(
                    analysis,
                    st.session_state.ats_weights,
                )

                st.session_state.match_analysis = analysis
                st.session_state.analysis_success = True

                progress.progress(100)

                status_box.update(
                    label="Analysis completed",
                    state="complete",
                    expanded=False,
                )

            st.session_state.page = "Analysis"
            st.rerun()

        except APIError as exc:
            status_box.update(
                label="Analysis could not be completed",
                state="error",
                expanded=True,
            )
            st.error(str(exc))

        except Exception as exc:
            status_box.update(
                label="Unexpected error",
                state="error",
                expanded=True,
            )
            st.error(f"Unexpected error: {exc}")


# ---------------------------------------------------------
# ATS score calculation
# ---------------------------------------------------------
def apply_weights(data, weights):
    """Calculate the ATS score consistently from component scores."""
    result = dict(data)

    pairs = [
        ("Skills_match_score", "Skills"),
        ("Experience_match_score", "Experience"),
        ("Education_match_score", "Education"),
        ("Keyword_match_score", "Keywords"),
    ]

    score = sum(
        float(result.get(field, 0)) * (weights[label] / 100)
        for field, label in pairs
    )

    score = round(score, 2)
    result["ATS_Score"] = score

    result["Verdict"] = (
        "Excellent Match" if score >= 80
        else "Good Match" if score >= 65
        else "Moderate Match" if score >= 45
        else "Low Match"
    )

    return result


# ---------------------------------------------------------
# Main application routing
# ---------------------------------------------------------
if not st.session_state.token:
    login_page()

else:
    render_sidebar()

    if st.session_state.page == "Workspace":
        workspace()

    elif st.session_state.page == "Analysis":
        if (
            st.session_state.analysis_success
            and st.session_state.match_analysis
        ):
            render_analysis(st.session_state.match_analysis)
            st.divider()

            if st.button(
                "✧  Optimize my resume",
                type="primary",
                use_container_width=True,
            ):
                try:
                    with st.spinner(
                        "Generating personalized ATS recommendations…"
                    ):
                        result = client().optimize_resume(
                            st.session_state.resume_text,
                            st.session_state.job_description,
                            st.session_state.match_analysis,
                            st.session_state.custom_api_key,
                        )

                    st.session_state.optimization_result = result
                    st.session_state.page = "Optimization"
                    st.rerun()

                except APIError as exc:
                    st.error(str(exc))

        else:
            st.info("Complete a successful analysis to view results.")

    elif st.session_state.page == "Optimization":
        if st.session_state.optimization_result is not None:
            render_optimization(
                st.session_state.optimization_result
            )
        else:
            st.info("Run resume analysis first.")
