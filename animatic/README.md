# Gaciu — 3D keyframe animatic

A visual interpretation of the supplied Polish lyrics: an owner misses his pet snail, searches, remembers happier days and imagines a return. The last shots are visual cutaways for the spoken peanut and proposal lines. The reunion is an imagined possibility, not a claim about the song's literal ending. The lyrics are embedded as an optional Polish subtitle track and are also supplied as `lyrics-pl.srt` verbatim from the prompt.

The video is a **stylized 3D keyframe animatic**, not photorealistic character animation: a small CPU ray tracer renders original 3D scenes, and slow camera pushes animate the resulting shots. The supplied MP3 is used as the soundtrack. No third-party 3D assets are required.

## Rebuild

Requires Python 3, NumPy, Pillow, and FFmpeg with libx264 and AAC support. Install `imageio-ffmpeg` to use its bundled FFmpeg, or provide `ffmpeg` on PATH. Run from the repository root:

```sh
python3 -m pip install numpy pillow imageio-ffmpeg
python3 animatic/render.py frames
python3 animatic/assemble.py frames Gaciu-animatic.mp4
```

The source MP3 must remain in the repository root with its original filename. The render produces 12 PNG keyframes; the final MP4 is 960×540 at 24 fps and runs for the full ~89-second soundtrack. The subtitles can be enabled in players that support MP4 subtitle tracks; the separate SRT is provided for others. The visual scenes are illustrative rather than a literal word-for-word transcription.
