from pathlib import Path
import json, subprocess, sys
import streamlit as st
from analyze import analyze

st.set_page_config(page_title="GeoVerse Style Studio",page_icon="🌍",layout="wide")
st.title("GeoVerse — Video Style Learning Studio")
st.caption("Analyze a reference video, review its measurable style profile, and save it for future original videos.")
st.warning("Local prototype. Uploaded videos are processed on this computer and are not sent to GitHub. Use only videos you own or are authorized to analyze.")
upload=st.file_uploader("1. Upload reference video",type=["mp4","mov","mkv","webm"])
if upload:
    work=Path("workspace"); work.mkdir(exist_ok=True)
    video=work/upload.name
    video.write_bytes(upload.getbuffer())
    if st.button("Analyze reference video",type="primary"):
        try:
            with st.spinner("Extracting video properties and sample frames..."):
                profile=analyze(video,work/"reference-analysis")
            st.session_state["profile"]=profile
            st.success("Analysis complete. Review the estimates below.")
        except Exception as e: st.error(str(e))
if "profile" in st.session_state:
    profile=st.session_state["profile"]
    st.subheader("2. Review and save the style profile")
    st.json(profile)
    name=st.text_input("Profile name",profile["profile_name"])
    if st.button("Save approved profile"):
        profile["profile_name"]=name
        dest=Path("profiles"); dest.mkdir(exist_ok=True)
        safe="".join(c.lower() if c.isalnum() else "-" for c in name).strip("-")
        (dest/f"{safe or 'geoverse-style'}.json").write_text(json.dumps(profile,indent=2),encoding="utf-8")
        st.success(f"Saved locally in profiles/{safe or 'geoverse-style'}.json")
st.divider()
st.subheader("3. Create a new video")
st.info("This first version saves a style profile. The starter renderer can assemble original/licensed images using its aspect-ratio settings. Automatic scriptwriting, voice cloning, scene generation and full motion matching are not included yet.")
st.code("python render.py --profile profiles/your-style.json --images assets/your-topic --title \"New topic\" --output output/draft.mp4",language="bash")
