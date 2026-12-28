# When should a Bengali-English speech translator ask for clarification?

[Preliminary report and study plan](REPORT.md) | [Case table](analysis/cases.csv) | [Original metrics](analysis/summary.json) | [Longer decode check](analysis/cap_summary.json) | [Listening instructions](LISTENING.md)

**Research only.** All speech is synthetic. No signal goes to a person or actuator automatically. A pass means eligible for review, not verified safe. No participant recordings, API keys, model weights, or private messages are included in the archives.

## Where to start

Listen to the same [Bengali measurement](runs/pilot02/inputs/06_bn_en_measurement.wav) through the [specialist cascade](runs/specialist/candidates/06_bn_en_measurement.wav) and [unified translator](runs/direct/candidates/06_bn_en_measurement.wav). The authored script is fifteen meters. The two English texts disagree; the monitor withheld both. Then compare the specialist’s [short](runs/specialist/candidates/04_bn_en_diplomatic.wav) and [longer](cap224/specialist/candidates/04_bn_en_diplomatic.wav) decode of the same [formal input](runs/pilot02/inputs/04_bn_en_diplomatic.wav). These targeted examples motivated follow-up work; they are not independent test data.

- `runs/pilot02`: the completed baseline. An earlier setup attempt failed during warm-up before scoring; the completed code leaves Whisper parameters in FP32 and uses FP16 decode.
- `runs/specialist`: paired Bengali ASR substitution. `script_mt` is a separate ideal-transcript diagnostic, never a runtime input.
- `runs/direct`: raw unified model generation plus an offline observer. Source audio lives in `runs/pilot02/inputs`. `cap224` is a post-hoc replay; direct audio was reused, not regenerated.
- `results.json` in each arm includes scripts, hypotheses, readbacks, scores, timings, thresholds via environment/monitor, and veto reasons. `heard` means machine re-transcription. `audio_sha256.json` records WAV hashes. See `cases.json` for the templates.
- Generate a fresh listening worksheet with the analysis command below. Give reviewers only the WAV pairs and blank ratings sheet from the generated listening folder and the instructions in LISTENING.md. Keep the key and report separate. For a new trial, independently re-randomize with a private seed before rating; these public results and the demonstration seed are not suitable for true blinding.

## Recompute metrics without a GPU

Clone to a short path, change into the folder with this file, and use Python 3.12 without `-O`. The Python standard library is sufficient here.

```powershell
python -X utf8 -m unittest -v test_pilot
python -X utf8 analyze.py --root runs --out analysis_check
```

Tests protect the **recorded** pilot, including its known failures. Do not change line endings in hashed scripts. Use a new output directory for each replay.

## Reproduce inference on a free local GPU

The local project already has `.venv` and `models`. For a fresh copy, use an isolated Python 3.12 environment with CUDA PyTorch installed first. The measured build was `2.12.0.dev20260408+cu128` on Windows, not a guarantee that the same wheel remains available. For the exact local setup the base Python already had CUDA Torch and the venv inherited system packages. Prefer a clean environment elsewhere. See [PyTorch installation options](https://pytorch.org/get-started/locally/). The pinned requirements list the tested non-Torch dependencies, not an exhaustive OS lockfile.

```powershell
python -m venv .venv
$py = ".\.venv\Scripts\python.exe"
# Install an appropriate CUDA PyTorch build in this venv before continuing.
& $py -m pip install -r requirements.txt
& $py -c "import torch; print(torch.__version__, torch.cuda.get_device_name(0)); assert torch.cuda.is_bf16_supported()"
nvidia-smi
# One-time public downloads. Skip when already cached.
& $py -c "import whisper; whisper.load_model('medium', device='cpu')"
& $py fetch_models.py
& $py fetch_bn.py
& $py fetch_direct.py
```

Allow about 15 GB for weights plus the environment. Public model revisions are pinned in the fetch scripts. Whisper medium is checked against its official checksum in `~/.cache/whisper`. No paid APIs or training. Check usage rights before downloading; see report. Use one visible, idle NVIDIA GPU, with physical index 0 matching the CUDA device. Do not run these concurrently. The startup utilization/memory guard is a snapshot, not a reservation.

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -X utf8 pilot.py --out repro/pilot02
& $py -X utf8 paired.py --baseline repro/pilot02 --out repro/specialist
& $py -X utf8 direct.py --baseline repro/pilot02 --out repro/direct
& $py -X utf8 review_direct.py --baseline repro/pilot02 --out repro/direct
& $py -X utf8 analyze.py --root repro --out analysis_rerun
& $py -X utf8 cap_check.py specialist --root repro --dest repro_long
& $py -X utf8 cap_check.py direct --root repro --dest repro_long
```

To reuse the exact original input bytes, use `runs/pilot02` in place of `repro/pilot02` for the three `--baseline` arguments and choose fresh output folders. The all-arm analysis expects all three sibling directories. The longer check defaults to `runs` as its input; it wraps only the Whisper decode cap, logs token lengths and never changes the original runs. In the longer direct comparison, environment/raw timing and output audio are copied from the original generator; only the observer is repeated. Timings and exact GPU outputs can vary. The reference guard and scoring thresholds have not been fit on native labels.
