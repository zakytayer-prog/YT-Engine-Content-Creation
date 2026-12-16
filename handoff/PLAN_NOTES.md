# Plan notes: Google Flow hook clips

Owner request: use the 50 Google Flow credits for short 2-5s video clips, hooks only, and rotate them.

## What the engine already supports

- Any entry in an episode's `scenes` list can be a video (`.mp4 .mov .webm .mkv .avi`).
- `engine/cinema_renderer.get_anim_frames` reads up to 4.6s of it, cover-cropped to 9:16. It never stretches.
- A hook clip goes in as `scenes[0]`, so it plays under beat 1 (the first ~2-3s). Beats 2-4 keep their stills.
- Example: `"scenes": ["assets/hooks/hook_A.mp4", "assets/gzb_007/scene_02.jpg", ...]`.

## Budget

- 50 credits at about 12 per clip comes to 4 clips.
- There is no Google Flow connector here, so the owner makes the clips in Flow from the prompts below. Then they drop the files into `assets/hooks/`.

## Reuse rule (important)

Do not rotate 4 clips across all 90 Shorts.

- That would put the same opening shot on each clip about 22 times.
- The opening shot is what both viewers and YouTube's reused/templated-content review notice first.
- It is the same pattern that makes two Shorts interchangeable, which the prompt forbids.

Rule:

- Each clip is used on **at most 2 Shorts**, and only where the clip actually matches beat 1.
- So 4 clips cover 8 of the strongest hooks.
- Every other Short keeps its own generated `scene_01` still, which the engine animates with push-ins and whip-cuts.
- `tools/queue.py` should refuse a run where one hook file appears in more than 2 episodes.

## Clip spec (for every prompt)

- 9:16 vertical, 4-5s, no cuts, no text, no logos, no on-screen words.
- Brand palette only: ink black, warm cream, one small warm orange light source at most. No blue or teal grade.
- Subject in the upper-middle. Keep the bottom 30% dark and quiet for captions.
- Calm and credible. No pickup-artist energy, no smirking, no flexing, no "room turns to look" shot.
- Slow, motivated camera: a push-in or a slow lateral move.

## The 4 prompts

1. **The queue** (for Shorts like gzb_001, «الطابور»)
   > Vertical 9:16, 5 seconds. Night, a narrow Cairo street outside a lit doorway. A line of young men waits, backs to camera. One man in a dark jacket steps out of the line to the side and stands still, calm, looking ahead. Slow push-in on him. Warm practical light from the doorway, deep black shadows, film grain, muted cream tones, one small orange lamp. No text.

2. **The pause before speaking** (hooks about nerves or approach)
   > Vertical 9:16, 4 seconds. Close-up of a man's hands resting still on a café table beside a small glass of tea, steam rising. His thumb stops tapping and the hands settle. Shallow depth of field, warm low light, black background, cream highlights. No faces, no text.

3. **The phone face-down** (hooks about texting and chasing)
   > Vertical 9:16, 4 seconds. Top-down shot of a phone lighting up on a dark wooden table with a message notification. A hand turns it face-down and slides it away. Moody low-key light, ink-black shadows, warm cream glow from the screen fading out. No readable text on the screen.

4. **The mirror reset** (hooks about self-image and identity)
   > Vertical 9:16, 5 seconds. A man in a dim bathroom splashes water on his face, then looks up into the mirror. His expression is steady and calm, not tough. Slow push-in on the reflection. Single warm bulb, deep shadows, cream skin tones, subtle grain. No text.

## Workflow once the clips exist

1. Save them as `assets/hooks/hook_queue.mp4`, `hook_hands.mp4`, `hook_phone.mp4` and `hook_mirror.mp4`.
2. I pick at most 2 matching Shorts per clip and set their `scenes[0]`.
3. I re-run preflight and render those Shorts. I check that frame 1 still shows the hook caption over the clip.

## One recurring man across scenes (owner decision 2026-12-15)

Without a reference, Seedream invents a new face per scene (gzb_002's first take had three different men).
`assets/cast/man_ref.png` is the cast reference: one Egyptian man, about 28, short dark curly hair, short
trimmed beard, dark olive overshirt over a black t-shirt. Every scene prompt is wired to it through the
image node's `images` input and starts with "Use the reference image for the man's identity: ...".
Price: 106 credits per scene with the reference, against 82 without (the run's own estimate_only overstated it).
queue.py should wire the reference for every episode; gzb_001 still has the uncast stills.

## Per-beat speed

`speed=[...]` on an episode in scripts_src sets a per-beat tempo. eleven_v4 ignores voice_settings.speed,
so tts.py applies a pitch-keeping `atempo` locally; speed 1.0 keeps the old signature so nothing is re-billed.
gzb_002 beat 1 runs at 1.1 so the first cut lands inside 2.0-3.0s (owner chose this over shortening the line).

## Video scenes and the pause-flash fix (2026-12-15)

- A scene can be a short video clip instead of a still. gzb_003 scene 1 is `assets/gzb_003/scene_01_clip.mp4`
  (owner-made 3s image-to-video clip from scene_01.jpg, trimmed to 2.7s, no audio). The renderer plays it from
  the shot's start. The episode JSON still lists scene_01.jpg (images.py check/thumb need a still), so the
  render list swaps the clip in; queue.py should do the same when `assets/<ep>/scene_0N_clip.mp4` exists.
- Fixed in engine/cinema_renderer.py: breath pauses between beats had no shot, and the renderer fell back to
  shots[-1], flashing the last scene for ~0.2s at every pause. Pauses now hold the current shot.
  gzb_001 and gzb_002 were rendered before the fix.

## The man's journey across all 90 Shorts (owner decision 2026-12-15)

- The same man (`assets/cast/man_ref.png`) appears in all 90 Shorts. Never replace him and never change the reference.
- Claude generates every scene image (ElevenLabs Seedream 5.5 with the reference); the owner does not.
  Before the batch, show the owner the changed prompts; spend no credits on the journey until the owner approves them.
- His state follows the course days, so the series reads as a slow before-and-after:
  - Early Shorts (days 1-3): tense, eyes down, hand on chest, shoulders closed.
  - Middle: noticing, pausing, starting to hold his ground, posture opening.
  - Last Shorts: calm, steady eye contact, relaxed posture; the same café and the same kind of woman walking in,
    to mirror the early scenes.
- Only the wording of his state changes per day. Keep varying the place (café, street, queue, rooftop, home),
  the other people, the time of night and the camera angle, so each Short looks new while he stays familiar.
- Reconsider only if the results log shows skip rates climbing for no other reason after 20-30 posts; then test
  a second character on a few Shorts and compare. Let the numbers decide.

## Egyptian accent tag (gzb_004, 2026-12-15)

- With language_code "ar" (eleven_v4 rejects "ar-EG"), the owner's spelling «إنتا … إتْعَمَلْ لَها» came out
  Syrian/Jordanian and slow (3.6s). The take that worked: text prefixed with "[Egyptian accent] [quickly] ",
  voice_settings stability 0.75, similarity_boost 0.9 (2.6s, owner approved the render).
- Only gzb_004 beat 1 uses it (assets/gzb_004/beat_1.wav, its .sig written for the plain text so tts.py keeps it).
  If the accent drifts again, use this take recipe for that beat. queue.py could offer it as the retry for accent drift.
- A clip can now cover several shots: gzb_004 uses scene_01_clip.mp4 (owner clip, muted, slowed to 8.5s) for
  beats 1 and 2. The render list sets scenes[0] and scenes[1] to the clip.

## Dark Needle curriculum as an idea source (owner, 2026-12-16)
- The owner shared "The Dark Needle" library (73 videos in 8 categories) as a source of ideas. 18 ideas were added to the Scripts sheet as gzb_091 to gzb_108 (rows 92-109, "Idea bank"). Each has a draft hook in column E and the angle in column M. The owner writes the lines in their own spelling.
- Use: Category 1 (mindset), Category 8 (social skills), Category 4 (listening, emotional questions; the 36 questions are Aron 1997, so cite the source), 6.9 red flags, 1.7 standards.
- Use only as "protect yourself" content: 3.5 variable reward, 7.1 Barnum effect, 7.3 emotional debt loop, 7.6 quake and reconciliation.
- Do not use (brand: calm and credible, never pickup-artist; no unsourced stats):
  - 2.1-2.7 sweeping claims about women
  - the "7% words / 93% body" figure, a misreading of Mehrabian
  - jealousy (6.10) and punish/reward (3.9)
  - deliberate hot/cold
  - requests -> demands -> taken compliance (3.7)
  - retrying touch after she moves your hand (5.3)
  - "she must wear what you want" (6.1)
  - covert persuasion and weak points (7.2, 7.4, 7.5)
  - the fake phone opener (5.1)
  - videos 4 and 65
