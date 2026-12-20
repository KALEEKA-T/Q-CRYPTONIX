"""Visual-input diagnostics workspace."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import streamlit as st
from bb84.dashboard import apply_branding, page_header

apply_branding("Visual entropy lab")
page_header("02 / SUPPLEMENTAL INPUT", "Visual entropy laboratory", "Capture a frame, upload image sequences or analyse a recorded clip. Visual data is supplemental; operating-system entropy remains mandatory.")

@st.cache_data(show_spinner="Analysing image frames...")
def analyse_images(payloads: tuple[bytes, ...]):
    from bb84 import analyse_image_uploads
    return analyse_image_uploads(payloads)

@st.cache_data(show_spinner="Decoding video frames...")
def analyse_video(payload: bytes, filename: str):
    from bb84 import analyse_video_upload
    return analyse_video_upload(payload, filename=filename)

left, right = st.columns([1,1], gap="large")
with left:
    st.markdown("### Capture or upload frames")
    camera = st.camera_input("Take a snapshot")
    images = st.file_uploader("Upload image frames", type=["png","jpg","jpeg","bmp"], accept_multiple_files=True)
with right:
    st.markdown("### Analyse recorded footage")
    clips = {
        "No bundled benchmark": None,
        "Lava lamp benchmark 01": "Lava_lamp_(oT)_01_ies.ogv",
        "Lava lamp benchmark 02": "Lava_lamp_(oT)_02_ies.ogv",
        "Lava lamp benchmark 05": "Lava_lamp_(oT)_05_ies.ogv",
    }
    choice = st.selectbox("Repository benchmark clip", list(clips))
    video = st.file_uploader("Or upload a video", type=["ogv","mp4","mov","avi","mkv"])
    st.caption("Video decoding samples up to 120 frames; camera capture is a single snapshot.")

if st.button("Analyse visual source", type="primary", use_container_width=True):
    try:
        if clips[choice]:
            path = ROOT / "datasets" / "lava_lamp" / "raw" / clips[choice]
            if not path.is_file():
                raise FileNotFoundError(f"Benchmark file not found: {path.name}")
            digest, report = analyse_video(path.read_bytes(), path.name)
        elif video is not None:
            digest, report = analyse_video(video.getvalue(), video.name)
        else:
            payloads = tuple([f.getvalue() for f in (images or [])] + ([camera.getvalue()] if camera else []))
            if not payloads:
                raise ValueError("Capture a snapshot or upload image/video data first.")
            digest, report = analyse_images(payloads)
        st.session_state["visual_digest"] = digest
        st.session_state["visual_report"] = report.to_dict()
        st.success("Visual input processed. Digest saved for the hybrid BB84 simulator.")
    except Exception as exc:
        st.error(f"Visual analysis failed: {exc}")

report = st.session_state.get("visual_report")
if report:
    st.divider()
    st.markdown("### Source diagnostics")
    a,b,c,d = st.columns(4)
    a.metric("Frames processed", report["frames_processed"])
    b.metric("Pixel bytes", f'{report["bytes_processed"]:,}')
    c.metric("Byte entropy (diagnostic)", f'{report["empirical_byte_entropy_bits_per_byte"]:.3f} bits')
    d.metric("Duplicate frames", f'{report["duplicate_frame_fraction"]:.1%}')
    st.metric("Unique-byte fraction", f'{report["unique_byte_fraction"]:.1%}')
    with st.expander("Inspect digest and full report"):
        st.code(report["digest_hex"])
        st.json(report)
    st.download_button("Download visual-source report", __import__("json").dumps(report, indent=2), "q-cryptonix-visual-report.json", "application/json")
    st.info("Important: byte-frequency entropy is not a validated min-entropy estimate. The visual digest is supplemental input only; it does not receive entropy credit and cannot replace OS randomness.")
else:
    st.info("No visual source has been analysed in this session yet.")
