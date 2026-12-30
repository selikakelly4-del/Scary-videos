# Daily scary story Shorts: how to make one
Example code for the first video, "House Report". Each new video needs a new story, new art and a new storytelling idea; do not just reskin it.

1. Copy maker/ to a scratch folder and work there.
2. story.py: list of (scene, clock, count, spoken text, caption, gap in seconds). The clock/count overlay belongs to House Report; replace or drop it in render.py.
3. audio.py: narration with ffmpeg's built-in flite voices (slt, kal16, awb, rms), drone, clicks, thuds. Sound cues use line numbers from House Report: re-time them. Writes mix.wav and time.json. The voice is robotic, so prefer narrators it suits (device, recording, phone line, radio, lift, log) or change pitch and effects.
4. art.py: drawn scenes, 1242x2208, flat shapes multiplied by soft light. Draw new scenes for the new story.
5. render.py test: sheet of key frames. Look at it before the full render; scenes easily come out too dark. Its times and scene names are specific to House Report.
6. build.sh name.mp4: full render, 1080x1920, 30 fps. Must stay under 100 MB. Delete time.json after changing the story.

Captions: centred near x=500, y 1240-1500, so YouTube buttons do not cover them.
No gore, real people, copyrighted characters or lyrics, self-harm, or harm to children.

log.md lists every story made, so none repeats.
