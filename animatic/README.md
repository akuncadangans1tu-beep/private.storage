# Gary Come Home — Polish 3D animatic

A stylized interpretation of the supplied Polish audio and lyrics, with SpongeBob missing Gary, searching for him, remembering their time together, and imagining a reunion. The final shots are visual cutaways for the spoken peanut and proposal lines. This is a **simple stylized 3D animatic**, not photorealistic animation.

Unlike the first keyframe-only version, this version renders a new 3D scene for every animation frame. SpongeBob walks and gestures; Gary crawls, blinks and moves his eye stalks; and the camera moves through the scenes. The animation is rendered at 8 frames per second and motion-interpolated to 24 fps for the final 960×540 video. The soundtrack is the original supplied MP3.

The supplied Polish lyrics are **burned into the picture** and also included as an optional subtitle track and as `lyrics-pl.srt`. The provided final subtitle lasted just 20 milliseconds, so it has been extended through the end of the song to make it readable; the supplied words have otherwise been left as given.

## Rebuild

Requires Python 3, NumPy, Pillow and FFmpeg with libx264, AAC, libass subtitles and motion interpolation. `imageio-ffmpeg` provides a suitable FFmpeg build, or use an equivalent FFmpeg on PATH. Run from the repository root:

```sh
python3 -m pip install numpy pillow imageio-ffmpeg
python3 animatic/animate.py /tmp/gary-frames.mp4
python3 animatic/assemble.py /tmp/gary-frames.mp4 Gaciu-animatic.mp4
```

The source MP3 must remain in the repository root with its original filename. Rendering on CPU may take several minutes. `render.py` also supports generating a set of still previews: `python3 animatic/render.py frames`.
