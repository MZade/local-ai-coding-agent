#!/bin/zsh
# Set up a local Qwen model for Claude Code on an Apple Silicon Mac.
# Usage: ./install.sh                 scripts, llama.cpp and Qwen4 (32 GB download)
#        ./install.sh --light         also mlx-lm and Qwen3.6 (20.4 GB download)
#        ./install.sh --scripts-only  only the scripts and the test app
set -e
here="${0:A:h}"; bin=~/.local/bin; share=~/.local/share/qwen-test-hard
models=~/.local/share/qwen-models/Qwen4-35B-A3B-UD-IQ4_XS
repo=unsloth/Qwen4-35B-A3B-GGUF; light=0; scripts=0
for arg in "$@"; do case "$arg" in
  --light) light=1 ;; --scripts-only) scripts=1 ;;
  *) sed -n '2,5p' "$0"; exit 1 ;;
esac; done

[ "$(uname -sm)" = "Darwin arm64" ] || { echo "This setup needs an Apple Silicon Mac." >&2; exit 1; }
command -v claude >/dev/null || echo "Note: Claude Code is not installed yet; claude-local needs it."

echo "== scripts"
mkdir -p $bin $share
for f in "$here"/bin/*; do
  t=$bin/${f:t}
  [ -f $t ] && ! cmp -s "$f" $t && { cp $t $t.bak; echo "kept your old version as $t.bak"; }
  cp "$f" $t; chmod +x $t
done
cp -R "$here"/test-app/. $share/
case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) echo "Add ~/.local/bin to your PATH, for example in ~/.zshrc:"; echo '  export PATH="$HOME/.local/bin:$PATH"' ;; esac
[ $scripts = 1 ] && { echo "Done (scripts only)."; exit 0; }

command -v brew >/dev/null || { echo "Install Homebrew first: https://brew.sh" >&2; exit 1; }
[ $(($(sysctl -n hw.memsize) / 1073741824)) -ge 32 ] || echo "Warning: this was tested with 32 GB of memory; less is unlikely to work."
echo "== llama.cpp"; brew install llama.cpp jq

echo "== Qwen4, 4-bit (32 GB; run this script again to continue an interrupted download)"
mkdir -p $models; cd $models
curl -sfL "https://huggingface.co/api/models/$repo/tree/main/UD-IQ4_XS" |
  jq -r '.[]|select(.lfs)|"\(.lfs.oid) \(.size) \(.path)"' > checksums.txt
[ -s checksums.txt ] || { echo "Could not read the file list from Hugging Face." >&2; exit 1; }
while read sum size file; do
  [ "$(stat -f %z ${file:t} 2>/dev/null)" = "$size" ] ||
    curl -fL -C - -o ${file:t} "https://huggingface.co/$repo/resolve/main/$file"
done < checksums.txt
awk '{sub(".*/","",$3); print $1 "  " $3}' checksums.txt | shasum -a 256 -c

if [ $light = 1 ]; then
  echo "== mlx-lm and Qwen3.6, 4-bit (20.4 GB)"; brew install uv
  uv tool install --force --python 3.13 "mlx-lm[server] @ git+https://github.com/ml-explore/mlx-lm.git@c5e2f287bf6534c41efe5f19933f594d2f04a44d"
  "$(uv tool dir)/mlx-lm/bin/hf" download mlx-community/Qwen3.6-35B-A3B-4bit
fi
echo "Done. Go to a project folder and run: claude-local"
