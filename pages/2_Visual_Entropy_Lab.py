"""Visual-input diagnostics workspace."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import streamlit as st
from bb84.dashboard import apply_branding, page_header

apply_branding("Visual entropy lab")
page_header(
    "02 / SUPPLEMENTAL INPUT",
    "Visual entropy laboratory",
    "Prepare both recorded-video and live-camera inputs for the three-condition research comparison. Visual data is supplemental; operating-system entropy remains mandatory.",
)


@st.cache_data(show_spinner="Analysing image frames...")
def analyse_images(payloads: tuple[bytes, ...]):
    from bb84 import analyse_image_uploads
    return analyse_image_uploads(payloads)


@st.cache_data(show_spinner="Decoding video frames...")
def analyse_video(payload: bytes, filename: str):
    from bb84 import analyse_video_upload
    return analyse_video_upload(payload, filename=filename)


st.markdown("### 1 · Recorded video source")
st.write("Choose a repository Lava Lamp benchmark or upload a recorded clip.")
clips = {
    "No bundled benchmark": None,
    "Lava lamp benchmark 01": "Lava_lamp_(oT)_01_ies.ogv",
    "Lava lamp benchmark 02": "Lava_lamp_(oT)_02_ies.ogv",
    "Lava lamp benchmark 05": "Lava_lamp_(oT)_05_ies.ogv",
}
choice = st.selectbox("Repository benchmark clip", list(clips))
video = st.file_uploader("Upload recorded video", type=["ogv", "mp4", "mov", "avi", "mkv"])

st.divider()
st.markdown("### 2 · Live camera source")
st.write("Allow camera access and capture a fresh snapshot. This is a still image, not continuous live video.")
camera = st.camera_input("Capture live-camera snapshot")

st.divider()
st.markdown("### 3 · Optional image-frame upload")
images = st.file_uploader(
    "Upload one or more image frames",
    type=["png", "jpg", "jpeg", "bmp"],
    accept_multiple_files=True,
)

if st.button("Process available visual sources", type="primary", use_container_width=True):
    sources = {}
    reports = {}
    try:
        selected_clip = None
        if clips[choice]:
            selected_clip = ROOT / "datasets" / "lava_lamp" / "raw" / clips[choice]
            if not selected_clip.is_file():
                raise FileNotFoundError(f"Benchmark file not found: {selected_clip.name}")
            video_payload, video_name = selected_clip.read_bytes(), selected_clip.name
        elif video is not None:
            video_payload, video_name = video.getvalue(), video.name
        else:
            video_payload, video_name = None, None

        if video_payload is not None:
            digest, report = analyse_video(video_payload, video_name)
            sources["recorded_video"] = digest
            reports["Recorded video"] = report.to_dict()

        if camera is not None:
            digest, report = analyse_images((camera.getvalue(),))
            sources["live_camera"] = digest
            reports["Live camera snapshot"] = report.to_dict()

        if images:
            digest, report = analyse_images(tuple(item.getvalue() for item in images))
            sources["uploaded_images"] = digest
            reports["Uploaded image frames"] = report.to_dict()

        if not sources:
            raise ValueError("Select a recorded clip, upload video/images, or capture a camera snapshot.")

        st.session_state["visual_sources"] = sources
        st.session_state["visual_reports"] = reports
        # Preserve compatibility with the BB84 simulator's single supplemental digest.
        latest = next(reversed(sources.values()))
        st.session_state["visual_digest"] = latest
        st.success(f"Processed {len(sources)} visual source(s). Inputs are saved for this browser session.")
    except Exception as exc:
        st.error(f"Visual analysis failed: {exc}")

reports = st.session_state.get("visual_reports", {})
if reports:
    st.markdown("### Processed-source diagnostics")
    for source_name, report in reports.items():
        with st.expander(source_name, expanded=True):
            a, b, c, d = st.columns(4)
            a.metric("Frames processed", report["frames_processed"])
            b.metric("Pixel bytes", f'{report["bytes_processed"]:,}')
            c.metric("Byte entropy (diagnostic)", f'{report["empirical_byte_entropy_bits_per_byte"]:.3f} bits')
            d.metric("Duplicate frames", f'{report["duplicate_frame_fraction"]:.1%}')
            st.metric("Unique-byte fraction", f'{report["unique_byte_fraction"]:.1%}')
            st.download_button(
                f"Download {source_name.lower()} report",
                __import__("json").dumps(report, indent=2),
                f"q-cryptonix-{source_name.lower().replace(' ', '-')}-report.json",
                "application/json",
                key=f"download-{source_name}",
            )
    sources = st.session_state.get("visual_sources", {})
    st.caption(
        "Comparison readiness: "
        f"recorded video {'ready' if sources.get('recorded_video') else 'missing'} · "
        f"live camera {'ready' if sources.get('live_camera') else 'missing'}"
    )
    st.info(
        "Important: byte-frequency entropy is not a validated min-entropy estimate. "
        "Recorded footage is replayable. The visual digest is supplemental input only; "
        "it does not receive entropy credit and cannot replace OS randomness."
    )
else:
    st.info("No visual sources have been processed in this session. Process a recorded video and a camera snapshot to enable the three-condition comparison.")
