# GeoVerse voiceover integration — Fish Speech

This integration adds self-hosted Fish Speech voiceover production to GeoVerse. It does not call the paid Fish Audio hosted API.

## Upstream project

- Repository: https://github.com/fishaudio/fish-speech
- Documentation: https://speech.fish.audio/install/
- Model choices (official current requirements): **Drama 3** needs an NVIDIA GPU with at least 48 GB VRAM (FP8); **S2-Pro** needs about 24 GB VRAM for GPU inference and is also documented for CPU use. Do not select a checkpoint until its license is cleared for the channel's intended use.
- Fish Speech is a text-to-speech engine. It generates narration audio; it does not edit footage, create maps, or upload videos by itself.

## Important hardware constraint

Do not run model inference on a standard GitHub-hosted runner. Official installation guidance lists Drama 3 at a minimum 48 GB NVIDIA GPU VRAM (FP8), while S2-Pro is 4B and needs around 24 GB VRAM for GPU use; CPU support is documented for S2-Pro but may be too slow for practical batch production. GitHub Actions can orchestrate a self-hosted machine, but GitHub does not supply a free GPU.

## License gate — read before publishing

The upstream repository currently states that the code and Drama 3 model weights are under the Fish Audio Community License, while S2-Pro weights remain under the Fish Audio Research License. These are not interchangeable. Before using generated narration in monetized videos, review the exact current license for the selected checkpoint and confirm that GeoVerse's use qualifies. Do not assume S2-Pro is cleared for commercial YouTube use.

- License: https://github.com/fishaudio/fish-speech/blob/main/LICENSE
- Never clone or imitate a real person's voice without their prior consent.
- Use an original voice or a voice for which GeoVerse has documented permission.

## Safe GeoVerse workflow

1. Write and fact-check an English script; keep source URLs with the episode brief.
2. Run Fish Speech locally on a GPU workstation or a properly configured self-hosted GPU runner.
3. Generate narration to an episode-specific folder; listen to the complete audio.
4. Correct pronunciation, pacing, pauses and factual names manually.
5. Use the existing GeoVerse video workflow (Remotion/FFmpeg) to synchronize visuals and captions.
6. Run the existing media/export checks.
7. Upload as **private** for owner review. Never publish publicly without explicit approval.

## Current implementation status

- Fish Speech upstream project identified and documented.
- No Fish Audio paid API key is required for the self-hosted route.
- No model weights are stored in this repository.
- No narration has been generated yet.
- A GPU workstation or self-hosted GPU runner must be configured before inference can run. Keep model weights and generated audio out of Git; use local storage or GitHub Actions artifacts with appropriate retention.

## Next technical step

Configure a self-hosted GitHub Actions runner with labels `self-hosted`, `linux`, `x64`, `gpu`, install Fish Speech following the upstream instructions, and validate one short original English test script. Only after that smoke test passes should the narration stage be enabled for the full GeoVerse production pipeline.
