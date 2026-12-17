# ICU 79.1 build 101 with the CVE-2026-137326 fix

This branch rebuilds conda-forge's ICU 79.1 with
`recipe/icu-23572-compound-text-safeclone.patch`, a backport of
[ICU-23572](https://github.com/unicode-org/icu/commit/589ae9b8ee24409c0658d46c892830c5c2c89c52).
The patch applies cleanly to the 79.1 sources, and ICU's own test suite passes
with it, including the new clone cases in `cintltst`.

`.github/workflows/hirundo-icu.yml` builds the three platforms with conda-forge's
own build scripts on native GitHub runners. `check.sh` then compiles
`compound_text_clone.c` against each new archive. On Linux it runs under
valgrind: conda-forge's 79.1 build 0 reports a use after free there and build
101 runs clean. When every platform passes, the same run publishes the archives,
`repodata.json`, `SHA256SUMS` and `provenance.json` to a new
`packages/icu-79.1-101` branch, and refuses if that branch already exists.
