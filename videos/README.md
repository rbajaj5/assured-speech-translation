# Which number should play?

[Watch or download the MP4](https://github.com/rbajaj5/assured-speech-translation/raw/refs/heads/main/videos/bangla-queue.mp4) · [SRT](bangla-queue.srt) · [Audio timing and sources](timeline.json)

2:41, 1920 × 1080, 24 fps, H.264 with mono AAC. Captions and the Bengali scripts appear in the picture. [See the full protocol](../regional/README.md). The film replays retained results, not a real warning or an independently validated language benchmark.

| Time | What to listen for |
|---|---|
| 0:26 | সকালে পানি আসবে। and সকালে জল আসবে। Both scripts are meant to say that water will arrive in the morning. |
| 0:37 | The two English candidate recordings. One loses the object. A single synthetic voice produced both Bengali inputs, so a source pronunciation error is possible. |
| 1:09 | Original and corrected amounts, both in agent A's wording. |
| 1:25 | Routine volume draw 0. Half-speed simulation clock, unaltered speech speed. At simulated 5.243 seconds the timer plays the old amount. The new clip is ready at 5.257. The queue-aware player starts at 6.457. |
| 1:51 | All 6,144 routine schedules, not distinct speakers. The final match checks a limited set of concepts. |
| 2:19 | Lost replacement audio. Withholding a stale clip does not guarantee a usable answer. |

[Source evidence](../regional/matched/examples.json) · [Schedule counts](../regional/matched/summary.json) · [Bengali wording background](https://aclanthology.org/2023.c3nlp-1.8/)

## Production

No new translations were generated for the film. All eight examples come from the [MMS input WAVs](../regional/run/source/inputs) and [SeamlessM4T v2 outputs](../regional/run/direct/candidates). Only sample rate and playback level were adjusted. The captions show the intended input scripts or intermediate model text, not independent human transcriptions. Waveforms use the recording amplitudes. See [model credits and noncommercial terms](../regional/README.md#models-and-scope).

English commentary: [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) via [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx), voice af_heart. No cloning, music or external speech calls. The recorded CPU render and encode took 24.34 seconds excluding model inference, voice synthesis and verification. The original experiment used CUDA.

To rebuild from the repository root on Windows with Python 3.12, Segoe UI, Nirmala UI, Consolas, gh, FFmpeg and ffprobe, use a separate video environment. This regenerates the film files in videos/. The Kokoro model files are not in the repository.

```powershell
python -m venv verification/venv
$py = ".\verification\venv\Scripts\python.exe"
& $py -m pip install numpy==2.4.2 scipy==1.17.1 Pillow==12.1.1 freetype-py uharfbuzz==0.57.0
& $py -m pip install --target verification/voice kokoro-onnx==0.7.0 onnxruntime==1.32.0
gh release download model-files-v1.0 --repo thewh1teagle/kokoro-onnx -p kokoro-v1.0.onnx -p voices-v1.0.bin --dir verification/film
& $py videos/voice.py
& $py videos/scenes.py --preview
& $py videos/scenes.py
& $py videos/check.py
```

To verify an existing MP4 without regenerating it, only Python, NumPy, FFmpeg and ffprobe are needed. The checker decodes all frames, checks channel timings, and compares the decoded study clips with the original WAVs. Signal agreement is not a linguistic validation.
