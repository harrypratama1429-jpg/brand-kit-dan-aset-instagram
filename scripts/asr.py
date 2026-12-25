import sys
from faster_whisper import WhisperModel
m=WhisperModel("small",device="cpu",compute_type="int8")
for f in sys.argv[1:]:
    segs,info=m.transcribe(f,vad_filter=False)
    print("==",f,info.language,round(info.language_probability,2))
    for s in segs: print(f"  {s.start:5.1f}-{s.end:5.1f} [{s.no_speech_prob:.2f}] {s.text}")
