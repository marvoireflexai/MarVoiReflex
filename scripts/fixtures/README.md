# Fixed synthetic regression audio

These are synthetic Mandarin Windows SAPI Hanhan samples, not human recordings.
They are only ASR test input, not shipped as an end-user voice. The actual app
response must still come from Breeze2 neural speech and produce a valid WAV.

- mandarin-task.wav: 「請找出有汽車的照片。」 Existing fixture from feature/macos-preview; SHA-256 0df791dd86fb8cbf12ff5605c655d512f195fe8d3a41e6f4e0b5e1feda4b697a.
- mandarin-document.wav: 「幫我找春季活動的文案。」 Generated once in an isolated Windows SAPI test on 2026-11-30; SHA-256 96f6eb5f0e3f84e09cd0ee50a6ce95186a8a32284f4d6a24a93faf93d438a893.

Both are verified against local SenseVoice on Windows. Fixed input makes platform
regression reproducible without changing the production ASR pipeline. The previous
randomly generated Breeze2 input sometimes produced mistranscriptions, retained in
CI runs 46319929361 and 46321641410 (and the Windows retest). Fixed synthetic
fixtures do not measure physical microphone accuracy or real-world robustness.
