# themes/ — per-holiday personality as data

One folder per theme (`halloween/`, `christmas/`, ...) holding `settings.yaml`
(timings, clip pools, show hours), eye art, audio and lip sequences.
See `docs/architecture.md` §9.

**Status:** `halloween/settings.yaml` exists; the eye renderer reads its colors and blink
timing, and the brain its timings and clip pools. `halloween/lines.yaml` is the script
for every clip, and `halloween/audio/` holds a clip for each (Piper stand-ins until the
owner's recordings replace them; `audio/sources.yaml` says which). Make and check the
clips with `tools/voice` ([README](../tools/voice/README.md)). Eye art and lip sequences
come later.
