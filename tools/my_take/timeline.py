"""Trim long pauses (>0.6s -> 0.4s), keep every word. Writes voice_tight.wav + timeline.json (new times)."""
import json, subprocess, soundfile as sf, numpy as np
raw = json.load(open('whisper.json'))
TEXT = [
 "الناس كلها إكسايتد فشخ بسبب الـ AI", "واللي الـ AI بيعمله.. واو", "وبص بقى جامد إزاي.. وبص بيعمل إيه",
 "وبص بقى كل حاجة بقت خلاص شبه الحقيقي", "وأنا ليه مش إكسايتد زيكو كده؟", "أنا ليه كل ما بشوف الحاجات دي.. أخاف أكتر؟",
 "هو حضرتك عارف اللي بيحصل ده معناه إيه؟ ولا..", "ولا تقريبًا الناس مش واخدة بالها ولا إيه.. مش عارف", "بس هو خلاص يعني.. هي دي النهاية",
 "إنت عارف يعني إيه؟", "أي حد بقى يقدر يعمل أي حاجة دلوقتي", "يعني أي حد يقدر يعمل براند شكله جميل دلوقتي",
 "خلاص الموضوع بقى سهل جدًا جدًا", "أي حد بقى يقدر يعمل سوشيال ميديا تحفة", "أي حد بقى يقدر يعمل فيديو ويعمل قناة يوتيوب",
 "إنت عارف ده معناه إيه؟ عارف معناه إيه إن أي حد يقدر يعمل الحاجات دي؟", "إنها دي النهاية بتاعة الحاجات دي كلها.. خلاص",
 "الموضوع موضوع وقت.. سنة اتنين بالكتير", "والبزنس موديل ده كله بتاع السوشيال ميديا والفيوز والكلام ده كله",
 "كله كله كله.. إلى زوال", "الله أعلم بقى إيه اللي هييجي مكانه", "هنشوف.."]
assert len(TEXT) == len(raw), (len(TEXT), len(raw))
a, sr = sf.read('voice_in.mp3' if False else 'voice_full.wav')
dur = len(a) / sr
# keep-intervals: cut the middle of every long gap
keep, cur, PAD = [], 0.0, 0.4
for i in range(1, len(raw)):
    g0, g1 = raw[i-1]['end'], raw[i]['start']
    if g1 - g0 > 0.6:
        mid_cut0 = g0 + PAD / 2; mid_cut1 = g1 - PAD / 2
        keep.append((cur, mid_cut0)); cur = mid_cut1
keep.append((cur, min(dur, raw[-1]['end'] + 0.6)))
def remap(t):
    off = 0.0
    for s, e in keep:
        if t < s: return off
        if t <= e: return off + (t - s)
        off += e - s
    return off
fade = int(0.012 * sr)
parts = []
for s, e in keep:
    seg = a[int(s*sr):int(e*sr)].copy()
    seg[:fade] *= np.linspace(0, 1, fade)[:, None] if seg.ndim > 1 else np.linspace(0, 1, fade)
    seg[-fade:] *= np.linspace(1, 0, fade)[:, None] if seg.ndim > 1 else np.linspace(1, 0, fade)
    parts.append(seg)
sf.write('voice_tight.wav', np.concatenate(parts), sr)
segs = []
for i, s in enumerate(raw):
    segs.append({'i': i, 'start': round(remap(s['start']), 3), 'end': round(remap(s['end']), 3), 'text': TEXT[i],
                 'words': [round(remap(w['s']), 3) for w in s['words']]})
total = sum(e - s for s, e in keep) + 2.2  # + end frame
json.dump({'duration': round(total, 3), 'voice_end': round(sum(e - s for s, e in keep), 3), 'segments': segs}, open('timeline.json', 'w'), ensure_ascii=False, indent=1)
print('voice', round(sum(e-s for s,e in keep),2), 'video', round(total,2))
for s in segs: print(f"{s['i']:2d} {s['start']:6.2f}-{s['end']:6.2f} {s['text']}")
