# More realistic 3D sample

A 3.2-second test of the poster-painting sequence at 00:01.6–00:04.8 of the supplied reference. This is a more materially realistic **stylized** 3D interpretation, not a photorealistic or exact copy. The video contains a procedurally constructed Blender scene, Cycles lighting and shadows, sponge/skin/cloth/metal/paper textures, character and camera movement, and the corresponding reference audio. The supplied Polish lyric is burned in.

Rendered at 10 fps with Cycles and interpolated to 30 fps. Scene and materials are generated entirely in code; no downloaded models or texture assets. This sample is only 3.2 seconds, not a full reanimation.

## Rebuild

Use Blender 4.2 or a compatible Blender Python (`bpy`) environment, and FFmpeg with libx264, AAC, libass and minterpolate. With the supplied reference MP4 in the repository root:

```sh
blender -b -P realistic-sample/render_scene.py -- --frames /tmp/realistic-frames
python3 -m pip install imageio-ffmpeg
python3 realistic-sample/assemble.py /tmp/realistic-frames Gary-realistic-3D-sample.mp4
```

A single still preview can be produced by adding `--preview` after the `--` separator. CPU rendering can take several minutes.
