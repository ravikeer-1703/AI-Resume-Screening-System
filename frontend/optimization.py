import streamlit as st

def render_optimization(result):
    st.markdown('<div class="eyebrow">Next steps</div>', unsafe_allow_html=True)
    st.markdown('<h1 class="page-title">ATS <span>optimization</span></h1>', unsafe_allow_html=True)
    if isinstance(result, dict):
        content = result.get("recommendations") or result.get("result") or result.get("output") or str(result)
    else:
        content = str(result)
    st.markdown('<div class="optimization-panel">✦ Your personalized recommendations are ready. Review each suggestion and make sure every edit accurately represents your experience.</div>', unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown(content)
    c1, c2 = st.columns(2)
    with c1:
        st.download_button("⬇ Download as .txt", data=str(content),
            file_name="resume_optimization_recommendations.txt", mime="text/plain", use_container_width=True)
    with c2:
        st.download_button("⬇ Download as .md", data=str(content),
            file_name="resume_optimization_recommendations.md", mime="text/markdown", use_container_width=True)
