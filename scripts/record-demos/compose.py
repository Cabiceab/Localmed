#!/usr/bin/env python3
"""Quema subtítulos en español, añade intro/outro y arma el video general."""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output"
ART = Path("/opt/cursor/artifacts")
W, H = 1280, 720
FONT = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"

MODULES = [
    ("medicina-interna", "localmed_demo_medicina_interna.mp4"),
    ("cirugia-general", "localmed_demo_cirugia_general.mp4"),
    ("radiologia", "localmed_demo_radiologia.mp4"),
    ("pediatria", "localmed_demo_pediatria.mp4"),
    ("ginecologia-obstetricia", "localmed_demo_ginecologia_obstetricia.mp4"),
]


def run(cmd: list[str]) -> None:
    print("+", " ".join(cmd))
    subprocess.check_call(cmd)


def font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT if bold else FONT_REG, size)


def card(path: Path, title: str, subtitle: str, footer: str) -> None:
    img = Image.new("RGB", (W, H), (18, 52, 59))
    draw = ImageDraw.Draw(img)
    draw.rectangle((0, H - 12, W, H), fill=(196, 92, 38))
    draw.text((80, 230), title, fill=(255, 255, 255), font=font(48))
    draw.text((80, 310), subtitle, fill=(220, 232, 230), font=font(28, bold=False))
    draw.text((80, 620), footer, fill=(196, 210, 208), font=font(20, bold=False))
    img.save(path)


def still_to_mp4(png: Path, mp4: Path, seconds: float) -> None:
    run([
        "ffmpeg", "-y", "-loop", "1", "-i", str(png), "-t", f"{seconds:.2f}",
        "-r", "25", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "20",
        str(mp4),
    ])


def ass_time(seconds: float) -> str:
    seconds = max(0.0, seconds)
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = seconds % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def write_ass(captions: list[dict], dest: Path, shift: float = 0.0) -> None:
    lines = [
        "[Script Info]",
        "ScriptType: v4.00+",
        "PlayResX: 1280",
        "PlayResY: 720",
        "WrapStyle: 2",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: Default,Noto Sans,30,&H00FFFFFF,&H000000FF,&H0012343B,&HAA12343B,-1,0,0,0,100,100,0,0,3,0,0,2,36,36,28,1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    for item in captions:
        text = str(item["text"]).replace("\n", " ").replace("{", "(").replace("}", ")")
        start = ass_time(float(item["start"]) + shift)
        end = ass_time(float(item["end"]) + shift)
        lines.append(f"Dialogue: 0,{start},{end},Default,,0,0,0,,{text}")
    dest.write_text("\n".join(lines) + "\n", encoding="utf-8")


def probe_duration(path: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path),
    ], text=True).strip()
    return float(out)


def burn(webm: Path, captions: Path, dest: Path) -> None:
    ass = dest.with_suffix(".ass")
    data = json.loads(captions.read_text(encoding="utf-8"))
    write_ass(data["captions"], ass)
    # Escape for ffmpeg subtitles filter
    ass_esc = str(ass).replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")
    run([
        "ffmpeg", "-y", "-i", str(webm),
        "-vf", f"fps=25,scale=1280:720,subtitles='{ass_esc}'",
        "-c:v", "libx264", "-preset", "medium", "-crf", "26",
        "-pix_fmt", "yuv420p", "-an", "-movflags", "+faststart",
        str(dest),
    ])


def concat(parts: list[Path], dest: Path) -> None:
    lst = dest.with_suffix(".txt")
    lst.write_text("".join(f"file '{p}'\n" for p in parts), encoding="utf-8")
    run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
        "-c:v", "libx264", "-preset", "medium", "-crf", "26",
        "-pix_fmt", "yuv420p", "-an", "-movflags", "+faststart",
        str(dest),
    ])


def clip(src: Path, start: float, duration: float, dest: Path) -> None:
    run([
        "ffmpeg", "-y", "-ss", f"{start:.2f}", "-i", str(src), "-t", f"{duration:.2f}",
        "-c:v", "libx264", "-preset", "medium", "-crf", "26",
        "-pix_fmt", "yuv420p", "-an", str(dest),
    ])


def maybe_shrink(path: Path, limit_mb: float = 14.5) -> None:
    size = path.stat().st_size / (1024 * 1024)
    if size <= limit_mb:
        return
    tmp = path.with_suffix(".shrunk.mp4")
    run([
        "ffmpeg", "-y", "-i", str(path),
        "-c:v", "libx264", "-preset", "medium", "-crf", "30",
        "-pix_fmt", "yuv420p", "-an", "-movflags", "+faststart",
        str(tmp),
    ])
    tmp.replace(path)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    intro_png = OUT / "intro.png"
    outro_png = OUT / "outro.png"
    card(intro_png, "Localmed — IA médica 100% offline", "Apoyo clínico desde el primer hasta el cuarto nivel", "Casos ficticios · modo demostración")
    card(outro_png, "Localmed", "Herramienta de apoyo a la decisión clínica;", "no reemplaza el juicio médico")
    # The requested outro is one sentence; keep it readable on two lines.
    img = Image.new("RGB", (W, H), (18, 52, 59))
    draw = ImageDraw.Draw(img)
    draw.rectangle((0, H - 12, W, H), fill=(196, 92, 38))
    draw.text((70, 250), "Localmed", fill=(255, 255, 255), font=font(48))
    draw.text((70, 330), "Herramienta de apoyo a la decisión clínica;", fill=(220, 232, 230), font=font(28, bold=False))
    draw.text((70, 380), "no reemplaza el juicio médico", fill=(220, 232, 230), font=font(28, bold=False))
    img.save(outro_png)

    intro_mp4 = OUT / "intro.mp4"
    outro_mp4 = OUT / "outro.mp4"
    still_to_mp4(intro_png, intro_mp4, 3.2)
    still_to_mp4(outro_png, outro_mp4, 3.6)

    finals: dict[str, Path] = {}
    for mid, artifact_name in MODULES:
        webm = OUT / f"{mid}.webm"
        caps = OUT / f"{mid}.captions.json"
        if not webm.exists():
            raise SystemExit(f"Falta {webm}")
        burned = OUT / f"{mid}.burned.mp4"
        burn(webm, caps, burned)
        final = OUT / artifact_name
        concat([intro_mp4, burned, outro_mp4], final)
        maybe_shrink(final)
        finals[mid] = final
        print(f"{artifact_name}: {probe_duration(final):.1f}s  {final.stat().st_size/1024/1024:.2f} MB")

    # Overview: intro + short cuts from each module + outro. Target 60-90 s.
    overview_parts = [intro_mp4]
    cuts = [
        ("medicina-interna", 8.0, 11.0),
        ("cirugia-general", 10.0, 11.0),
        ("radiologia", 6.0, 12.0),
        ("pediatria", 9.0, 11.0),
        ("ginecologia-obstetricia", 9.0, 11.0),
    ]
    for mid, start, dur in cuts:
        piece = OUT / f"cut-{mid}.mp4"
        src = finals[mid]
        # start is relative to the finished video, which already includes the 3.2 s intro
        max_start = max(3.4, probe_duration(src) - dur - 3.8)
        clip(src, min(start + 3.2, max_start), dur, piece)
        overview_parts.append(piece)
    overview_parts.append(outro_mp4)
    overview = OUT / "localmed_demo_overview.mp4"
    concat(overview_parts, overview)
    maybe_shrink(overview)
    print(f"overview: {probe_duration(overview):.1f}s  {overview.stat().st_size/1024/1024:.2f} MB")

    if ART.is_dir():
        for path in list(finals.values()) + [overview]:
            shutil.copy2(path, ART / path.name)
            print("artifact", ART / path.name)


if __name__ == "__main__":
    main()
