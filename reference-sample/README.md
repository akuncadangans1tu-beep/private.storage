# 3-D reference remake: sample

A 3.2-second *approximate* 3-D recreation of 00:01.6–00:04.8 of the reference video, featuring the posters, paint bucket and brush, SpongeBob and Patrick, with the corresponding reference audio. This is a test of the look and motion, not a faithful or photorealistic shot-for-shot recreation. All the moving character and scene geometry is procedurally ray-traced; the poster lettering is composited over the render. The frames are rendered at 10 fps, then motion-interpolated to 30 fps. The Polish lyric is taken from the user's supplied SRT.

To reproduce, with the source video in the repository root:

```sh
python3 -m pip install numpy pillow imageio-ffmpeg
python3 reference-sample/create_sample.py Gary-reference-3D-sample.mp4
```

Requires FFmpeg with libx264, AAC, libass and minterpolate. On systems without the DejaVu fonts, adjust `fontpath` in the script.
