# ICU 79.1 with the CVE-2026-137326 fix

These archives rebuild conda-forge's `icu` 79.1 as build 101 for Linux x86-64,
Linux ARM64 and Apple Silicon. They add one patch, ICU's fix for
[ICU-23572](https://github.com/unicode-org/icu/commit/589ae9b8ee24409c0658d46c892830c5c2c89c52),
which gives the `x11-compound-text` converter its own clone function so a
cloned converter no longer frees memory that the original still uses.

`provenance.json` names the recipe commit, the build run, the source archive and
the patch, with their SHA-256 digests. Install an archive by its URL at this
branch's commit and check its SHA-256 against `SHA256SUMS`. Replace these
archives with conda-forge's once an ICU release includes the fix.
