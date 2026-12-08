# Workspace Rules & Development Protocol

1. **Always Document a Text Outline First:** Before moving ahead to a new edit or technique iteration, write or update a clear text outline in `pipeline/` summarizing what was done, exact parameters used, issues caught, and what to improve next.
2. **Store All Working Code Inside the Workspace (`pipeline/` & `remotion/`):** Never leave working scripts only in temporary/scratch folders. Every script used to transcribe, cut, storyboard, synthesize SFX, render overlays, or composite the final video must be saved in `pipeline/scripts/` (or `remotion/`) using portable `PROJECT_ROOT`-relative paths so the project can run later on this computer or be shared with someone else.
3. **Verify Before Declaring Done:** Always verify `ffprobe` streams, audio loudness (`loudnorm`), and rendered frames visually before finalizing an export.
4. **Preserve Raw Footage:** Never overwrite or modify source files inside `Raw photages/`.
