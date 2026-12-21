# GeoVerse voiceover integration — Fish Speech

This integration adds self-hosted Fish Speech voiceover production to GeoVerse. It does not call the paid Fish Audio hosted API.

## Upstream project

- Repository: https://github.com/fishaudio/fish-speech
- Documentation: https://speech.fish.audio/install/
- Model family: Drama 3 or S2-Pro. For GeoVerse, evaluate **Drama 3** first.
- Fish Speech is a text-to-speech engine. It generates narration audio; it does not edit footage, create maps, or upload videos by itself.

## Important hardware constraint

Do not run model inference on the standard GitHub-hosted runner. The current Drama 3 model is large (35B-A3B); inference requires a compatible local GPU environment and substantial VRAM/storage. GitHub Actions can orchestrate a self-hosted GPU runner, but GitHub does not provide that GPU for free.

## License gate — read before publishing

The upstream repository currently states that the code and model weights are under the Fish Audio Community License, while S2-Pro weights remain under the Fish Audio Research License. The current license includes conditions for commercial use and a revenue threshold, and hosted-service use has separate restrictions. Before using generated narration in monetized videos, review the exact current license and confirm that GeoVerse's use qualifies. Do not assume every checkpoint has identical terms.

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
