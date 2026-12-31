"""Generate the ~2:50 KURAL OpenVerse '26 Demo MP4 with neural English voice-over and real app screenshots."""
from __future__ import annotations

import asyncio
from pathlib import Path
import subprocess
import tempfile

import edge_tts
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"D:\KURAL-OpenVerse-26")
OUT_DIR = ROOT / "OpenVerse_26_Final_Submission"
SHOTS = OUT_DIR / "Project_Screenshots"
ARCH = OUT_DIR / "System_Architecture.png"
VIDEO_OUT = OUT_DIR / "KURAL_Demo.mp4"

W, H = 1920, 1080
VOICE = "en-US-AndrewNeural"

# (id, image_candidates, badge_text, caption_title, caption_sub, narration_text)
SCENES = [
    (
        "01_hook",
        ["01_landing.png"],
        "OPENVERSE '26  ·  TEAM THINKINNOV",
        "KURAL — Protecting wellbeing before crisis",
        "Academic success should never come at the cost of mental wellbeing.",
        "Students are often told to push harder, sleep less, and keep performing. "
        "Academic pressure can quietly turn into exhaustion, anxiety, and isolation, long before anyone notices. "
        "Meet KURAL, an emotionally intelligent academic wellbeing companion built by Team ThinkInnov."
    ),
    (
        "02_problem",
        ["01_landing.png", "02_demo_home.png"],
        "THE PROBLEM",
        "Beyond generic chatbots & single-label sentiment",
        "Students need multidimensional insight across conversations.",
        "Most wellbeing tools rely on generic chatbots, static surveys, or single-label sentiment analysis. "
        "They miss the multidimensional nature of student stress and cannot track meaningful emotional shifts over time. "
        "KURAL solves this by turning natural language conversations into interpretable, non-clinical wellbeing indicators."
    ),
    (
        "03_innovation",
        ["02_demo_home.png"],
        "CORE INNOVATION",
        "RoBERTa-large · 7D Profile · TEDA · ESI · ABRE",
        "Four judge-ready scenarios with transparent Live vs Synthetic labels.",
        "Under the hood, KURAL combines a fine-tuned RoBERTa-large seven-class emotion classifier, "
        "seven-dimensional emotional profiling, and longitudinal analytics — Temporal Emotion Drift Analysis, "
        "Emotional Stability Index, and Academic Burnout Risk Estimation — paired with explainable support."
    ),
    (
        "04_exam_stress",
        ["03_exam_stress_results.png"],
        "LIVE ROBERTA INFERENCE",
        "Scenario 1 — Examination Stress",
        "Real-time emotion detection, confidence, and empathetic reply.",
        "In Judge Demo Mode, no login is required. Running Scenario One — Examination Stress — "
        "sends a student's message about three upcoming exams straight to our live RoBERTa-large model, "
        "returning the detected emotion, confidence score, and a practical, non-clinical supportive response."
    ),
    (
        "05_radar",
        ["04_7d_radar_probs.png"],
        "7D EMOTIONAL PROFILE",
        "Seven-Dimensional Radar & Probability Distribution",
        "Stress · Anxiety · Depressive · Positive · Clarity · Social · Motivation",
        "Instead of a single label, KURAL projects the full seven-class emotion probability distribution "
        "onto seven wellbeing dimensions: Stress, Anxiety, Depressive Affect, Positive Affect, Cognitive Clarity, "
        "Social Connectedness, and Motivation — making the student's current state immediately interpretable."
    ),
    (
        "06_explain",
        ["05_explainability_recommendations.png"],
        "EXPLAINABLE AI (XRE)",
        "“Why this insight?” & Personalized Actions",
        "Transparent rule-based attributions — not SHAP or LIME.",
        "Every result includes a transparent Why This Insight panel, detailing contributing dimensions, "
        "confidence, historical context, recommendation rationale, and uncertainty. "
        "We explicitly document that these are rule-based pipeline attributions, not SHAP or LIME, "
        "and pair them with concrete academic micro-interventions."
    ),
    (
        "07_exhaustion",
        ["06_exhaustion_burnout_teda_esi_abre.png", "07_emotional_journey_exhaustion.png"],
        "SYNTHETIC HISTORY LABELED",
        "Scenario 2 — Progressive Exhaustion (TEDA · ESI · ABRE)",
        "Longitudinal risk estimation — never a clinical diagnosis.",
        "In Scenario Two — Progressive Academic Exhaustion — KURAL combines a live message with clearly labeled "
        "synthetic multi-session history. TEDA captures worsening drift across dimensions, ESI flags lower emotional "
        "stability, and ABRE estimates elevated burnout risk with clear contributing factors — strictly as risk estimation, not diagnosis."
    ),
    (
        "08_recovery",
        ["08_emotional_recovery.png", "09_emotional_journey_recovery.png"],
        "EMOTIONAL RECOVERY",
        "Scenario 3 — Tracking Positive Change Over Time",
        "Visualizing stress declining and motivation rebounding.",
        "And when a student breaks tasks into manageable steps, Scenario Three illustrates how KURAL's "
        "emotional journey chart highlights recovery — showing stress easing while positive affect and motivation climb. "
        "Again, synthetic history points are explicitly labeled for judge transparency."
    ),
    (
        "09_architecture",
        ["__ARCH__"],
        "ARCHITECTURE & CREDIBILITY",
        "Production-Ready Pipeline & Verified Research Metrics",
        "React (Vercel) · FastAPI (HF Spaces Docker) · RoBERTa-large (1.42 GB)",
        "Our architecture pairs a React and Recharts frontend with a FastAPI pipeline featuring safety screening, "
        "thread-pooled RoBERTa-large inference, and production CORS. "
        "Previously reported metrics include 65.13 percent accuracy and 89.18 percent seven-dimensional tolerance agreement."
    ),
    (
        "10_transparency",
        ["10_ai_transparency.png", "11_about_team.png"],
        "RESPONSIBLE AI & TEAM",
        "Honest Limits, Safety Pathway & Team ThinkInnov",
        "Neela Rathnam K U · Nashifa N · Tharunmithran S K",
        "Our AI Transparency page discloses per-class strengths, weaker classes like Optimism and Neutral, "
        "and our dedicated crisis safety pathway with support helplines. "
        "KURAL is built by Team ThinkInnov — Neela Rathnam, Nashifa, and Tharunmithran — for OpenVerse twenty-six."
    ),
    (
        "11_close",
        ["01_landing.png"],
        "THANK YOU  ·  OPENVERSE '26",
        "Because academic success should never come at the cost of mental wellbeing.",
        "KURAL · Team ThinkInnov · github.com/Neelarathnam/KURAL-OpenVerse-26",
        "KURAL helps students notice emotional strain earlier and take practical recovery steps, "
        "while staying transparent about uncertainty and non-clinical boundaries. "
        "Because academic success should never come at the cost of mental wellbeing. Thank you."
    ),
]


def load_font(size: int, bold: bool = False):
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for p in candidates:
        if Path(p).is_file():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def resolve_image(candidates: list[str]) -> Path | None:
    for c in candidates:
        if c == "__ARCH__" and ARCH.is_file():
            return ARCH
        p = SHOTS / c
        if p.is_file():
            return p
    return ARCH if ARCH.is_file() else None


def make_slide(img_path: Path | None, badge: str, title: str, sub: str, out_png: Path):
    canvas = Image.new("RGB", (W, H), (16, 40, 64))
    draw = ImageDraw.Draw(canvas)

    # Top subtle header bar
    draw.rectangle([0, 0, W, 62], fill=(13, 35, 57))
    f_badge = load_font(20, bold=True)
    f_title = load_font(34, bold=True)
    f_sub = load_font(22, bold=False)

    # Teal pill badge
    bw = int(draw.textlength(badge, font=f_badge)) + 36
    draw.rounded_rectangle([42, 13, 42 + bw, 49], radius=16, fill=(15, 118, 110))
    draw.text((60, 19), badge, font=f_badge, fill=(255, 255, 255))
    draw.text((W - 42, 19), "KURAL  ·  OpenVerse '26", font=f_badge, fill=(180, 200, 218), anchor="ra")

    # Main content image fitted cleanly inside [42..W-42, 78..H-138]
    box_x, box_y, box_w, box_h = 42, 78, W - 84, H - 220
    draw.rounded_rectangle([box_x - 3, box_y - 3, box_x + box_w + 3, box_y + box_h + 3],
                           radius=14, fill=(244, 247, 248), outline=(45, 212, 191), width=2)
    if img_path and img_path.is_file():
        im = Image.open(img_path).convert("RGB")
        iw, ih = im.size
        scale = min(box_w / iw, box_h / ih)
        nw, nh = int(iw * scale), int(ih * scale)
        im_r = im.resize((nw, nh), Image.Resampling.LANCZOS)
        px = box_x + (box_w - nw) // 2
        py = box_y + (box_h - nh) // 2
        canvas.paste(im_r, (px, py))

    # Bottom caption strip
    draw.rectangle([0, H - 122, W, H], fill=(13, 35, 57))
    draw.rectangle([0, H - 125, W, H - 122], fill=(15, 118, 110))
    draw.text((52, H - 104), title, font=f_title, fill=(255, 255, 255))
    draw.text((52, H - 56), sub, font=f_sub, fill=(186, 214, 224))
    canvas.save(out_png, quality=95)


def audio_duration(mp3_path: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(mp3_path)
    ]).decode().strip()
    return float(out)


def synth_sapi(text: str, wav_path: Path) -> None:
    safe_text = text.replace("'", "''")
    ps = (
        "Add-Type -AssemblyName System.Speech; "
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
        "$s.Rate = 0; "
        f"$s.SetOutputToWaveFile('{wav_path}'); "
        f"$s.Speak('{safe_text}'); "
        "$s.Dispose()"
    )
    subprocess.check_call(["powershell", "-NoProfile", "-Command", ps])


async def synth_all(tmp: Path):
    clips = []
    for sid, imgs, badge, title, sub, text in SCENES:
        audio_path = tmp / f"{sid}.mp3"
        ok = False
        for attempt in range(3):
            try:
                comm = edge_tts.Communicate(text, VOICE, rate="+18%")
                await comm.save(str(audio_path))
                ok = True
                break
            except Exception as exc:
                print(f"WARN {sid} edge-tts attempt {attempt+1} failed: {exc}")
                await asyncio.sleep(1.5)
        if not ok:
            audio_path = tmp / f"{sid}.wav"
            synth_sapi(text, audio_path)
            print(f"Fallback Windows TTS used for {sid}")
        dur = audio_duration(audio_path) + 0.25
        png = tmp / f"{sid}.png"
        make_slide(resolve_image(imgs), badge, title, sub, png)
        clips.append((sid, png, audio_path, dur))
        print(f"Prepared {sid}: {dur:.2f}s", flush=True)
    return clips


def build_video():
    with tempfile.TemporaryDirectory(prefix="kural_vid_") as td:
        tmp = Path(td)
        clips = asyncio.run(synth_all(tmp))
        total = sum(d for _, _, _, d in clips)
        print(f"Total narration duration: {total:.2f}s", flush=True)

        # If slightly over 175s, trim/speed lightly with atempo so video is always under 3:00 (target ~2:50)
        speed = 1.0
        if total > 174.0:
            speed = total / 170.0
            print(f"Applying gentle tempo factor {speed:.3f} to target ~170s (2:50)", flush=True)

        seg_paths = []
        for sid, png, audio_path, dur in clips:
            seg = tmp / f"{sid}.mp4"
            out_dur = dur / speed
            vf = (
                f"scale={W}:{H},"
                f"fade=t=in:st=0:d=0.35,fade=t=out:st={max(0.1, out_dur-0.35):.2f}:d=0.35,"
                f"format=yuv420p"
            )
            af = f"atempo={speed:.4f},apad" if speed > 1.001 else "apad"
            subprocess.check_call([
                "ffmpeg", "-y", "-v", "error",
                "-loop", "1", "-framerate", "25", "-i", str(png),
                "-i", str(audio_path),
                "-vf", vf,
                "-af", af,
                "-t", f"{out_dur:.3f}",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
                "-c:a", "aac", "-strict", "-2", "-b:a", "128k", "-ar", "44100", "-ac", "2",
                "-movflags", "+faststart",
                str(seg),
            ])
            seg_paths.append(seg)

        concat_txt = tmp / "concat.txt"
        concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in seg_paths), encoding="utf-8")
        VIDEO_OUT.parent.mkdir(parents=True, exist_ok=True)
        subprocess.check_call([
            "ffmpeg", "-y", "-v", "error",
            "-f", "concat", "-safe", "0", "-i", str(concat_txt),
            "-c", "copy", "-movflags", "+faststart",
            str(VIDEO_OUT),
        ])
        final_dur = audio_duration(VIDEO_OUT)
        print(f"DONE: {VIDEO_OUT} ({VIDEO_OUT.stat().st_size/1e6:.2f} MB, {final_dur:.1f}s)")


if __name__ == "__main__":
    build_video()
