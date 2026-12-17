#!/usr/bin/env bash
# Install the freshly built icu archive from the local channel and run the
# ICU-23572 check against it. On Linux the check runs under valgrind, so a use
# after free in the converter fails it even when it does not crash.
set -euo pipefail
subdir=$1
channel=$(cd "$2" && pwd)
here=$(cd "$(dirname "$0")" && pwd)
specs=(-s "icu==79.1=*_101")
if [[ $subdir == linux-* ]]; then
  # conda-forge's compiler targets the same glibc 2.17 sysroot as the build.
  # Ubuntu's valgrind runs on the runner's own glibc, whose debug symbols it needs.
  specs+=(-s c-compiler)
  sudo apt-get update -q >/dev/null
  sudo apt-get install -y -q valgrind libc6-dbg >/dev/null
fi
pixi exec --channel "file://$channel" --channel conda-forge "${specs[@]}" -- bash -euo pipefail -c '
  cd "$(mktemp -d)"
  cc=$(ls "$CONDA_PREFIX"/bin/*-linux-gnu-cc 2>/dev/null || echo /usr/bin/cc)
  "$cc" -I"$CONDA_PREFIX/include" -o compound_text_clone "$1/compound_text_clone.c" \
    -L"$CONDA_PREFIX/lib" -Wl,-rpath,"$CONDA_PREFIX/lib" -licuuc
  grep -h "\"build\"" "$CONDA_PREFIX"/conda-meta/icu-79.1-*.json
  if [[ $2 == linux-* ]]; then
    /usr/bin/valgrind -q --error-exitcode=99 ./compound_text_clone
  else
    ./compound_text_clone
  fi
' check "$here" "$subdir"
