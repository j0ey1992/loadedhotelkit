#!/bin/bash
# The same as begin.ps1, for Mac and Linux.
own="${LOADED_HOME:-$HOME/.local/share/loaded-creator}"; mkdir -p "$own"; say(){ echo "  $1"; }; halt(){ echo; say "$1"; read -r -p "  Press Enter to close" _; exit 1; }
echo; say "LOADED HOTEL"; say "Make a game, a room, a character or furniture. No coding."; echo
export PATH="$own/py/bin:$own/node/bin:$own/codex/node_modules/.bin:$HOME/.local/bin:$HOME/.grok/bin:$PATH"
good(){ command -v node >/dev/null && node -e 'const[a,b]=process.versions.node.split(".").map(Number);process.exit(a>22||a===22&&b>=18?0:1)'; }
if ! good; then
 say "Getting ready. This happens once and takes a minute."
 os=$([ "$(uname -s)" = Darwin ] && echo darwin || echo linux); arch=$(case "$(uname -m)" in arm64|aarch64) echo arm64;; *) echo x64;; esac)
 v=$(curl -fsSL https://nodejs.org/dist/index.tab | awk -F'\t' '$1 ~ /^v2[24]\./ && $10 != "-" {print $1; exit}'); n="node-$v-$os-$arch"
 curl -fsSL "https://nodejs.org/dist/$v/$n.tar.gz" -o "$own/node.tgz" || halt "The download did not work. Check your internet and start again."
 want=$(curl -fsSL "https://nodejs.org/dist/$v/SHASUMS256.txt" | awk -v f="$n.tar.gz" '$2==f{print $1}'); have=$( (sha256sum "$own/node.tgz" 2>/dev/null || shasum -a 256 "$own/node.tgz") | cut -d' ' -f1)
 [ -n "$want" ] && [ "$want" = "$have" ] || { rm -f "$own/node.tgz"; halt "The download arrived damaged. Try again."; }
 mkdir -p "$own/node" && tar -xzf "$own/node.tgz" -C "$own/node" --strip-components 1; rm -f "$own/node.tgz"; good || halt "That did not work. Start again."
fi
[ -x "$own/py/bin/python" ] || say "Getting the drawing tools."
node start/python.mjs "$own" || halt "The drawing tools did not arrive. Check your internet and start again."
who="${LOADED_HELPER:-$(cat "$own/helper.txt" 2>/dev/null)}"
while [ "$who" != claude ] && [ "$who" != codex ] && [ "$who" != grok ]; do say "Which one do you have?"; echo; say "1  Claude (a paid plan)"; say "2  ChatGPT"; say "3  Grok"; echo; read -r -p "  Type 1, 2 or 3 and press Enter: " k || exit 1; case "$k" in 1) who=claude;; 2) who=codex;; 3) who=grok;; esac; done; echo "$who" > "$own/helper.txt"
if ! command -v "$who" >/dev/null; then
 if [ "$who" = claude ]; then say "Fetching Claude Code from Anthropic. This happens once."; curl -fsSL https://claude.ai/install.sh | bash >/dev/null; elif [ "$who" = grok ]; then say "Fetching Grok Build from xAI. This happens once and can take a few minutes."; curl -fsSL https://x.ai/cli/unified/install.sh | bash >/dev/null; else say "Fetching Codex from OpenAI. This happens once."; npm install --silent --no-fund --no-audit --prefix "$own/codex" @openai/codex >/dev/null; fi
 command -v "$who" >/dev/null || halt "That did not work. Check your internet and start again."
fi
say "Your browser may ask you to sign in with your own account. After that, just say what you want to make."; echo
exec node start/live.mjs --run "$who"
