# Wave two, group godot: the Godot 4.7.2 binary alone, for interactive.play's Godot games (worker/play.py runs it
# --headless; no display, no export templates). cli_tools installs it through this file, so the open image is
# unchanged; the hosted image names this group alone (carries/hosted.env), not the rest of cli_tools. Sourced by
# render_cpu.sh when RENDER_WAVE2=1; defines wave2_godot_install and wave2_godot_check only. Pins as cli_tools.sh's
# header says (measured 2026-11-27); the licence note is images/licenses/godot/.

wave2_godot_install() {
  declare -F light_fetch >/dev/null || render_fail "wave2 godot needs render_cpu.sh's light_fetch (RENDER_LIGHT_SET=1)"
  local w=/tmp/wave2-godot godot_url godot_bytes godot_sha exe ver
  rm -rf "$w" && mkdir -p "$w"
  case "$RENDER_ARCH" in
    amd64)
      godot_url=https://github.com/godotengine/godot/releases/download/4.7.2-stable/Godot_v4.7.2-stable_linux.x86_64.zip
      godot_bytes=77860424 godot_sha=cadd3204e728a35d3f13adb7fd0d7902636b79f6b95c40c265eb73b6c35329e4 ;;
    arm64)
      godot_url=https://github.com/godotengine/godot/releases/download/4.7.2-stable/Godot_v4.7.2-stable_linux.arm64.zip
      godot_bytes=77008699 godot_sha=5dd0d86405cf7e8adf79fb6377b38ba682a2846cb378ffe5364f38c01ad29b9d ;;
    *) render_fail "wave2 godot has no pins for $RENDER_ARCH" ;;
  esac
  mkdir -p /opt/tools/bin
  # Godot 4.7.2 (the editor binary, which also runs projects and --script headless). The zip holds the one executable.
  # Each version is read into a variable before grep: under pipefail a grep -q that stops early fails the pipe.
  light_fetch "$godot_url" "$w/godot.zip" "$godot_bytes" "$godot_sha"
  rm -rf /opt/tools/godot && mkdir -p /opt/tools/godot
  python3 -I -m zipfile -e "$w/godot.zip" /opt/tools/godot
  exe="/opt/tools/godot/$(basename "${godot_url%.zip}")"
  [ -f "$exe" ] || render_fail "the Godot zip holds no $(basename "$exe")"
  chmod 755 "$exe" && ln -sfn "$exe" /opt/tools/bin/godot
  ver="$(/opt/tools/bin/godot --headless --version 2>&1 | tail -n 1)"
  grep -q '^4\.7\.2\.stable' <<<"$ver" || render_fail "godot reports $ver"
  # Godot's COPYRIGHT.txt (every third-party component compiled in) is fetched at the tag by its size and sha256, not
  # committed: it carries contributors' email addresses, which the public export refuses.
  light_fetch https://raw.githubusercontent.com/godotengine/godot/4.7.2-stable/COPYRIGHT.txt /opt/tools/godot/COPYRIGHT.txt \
    100108 cb1980c88089573bcacd7221d777c689bb8bbd778799f24c27fca0fe5f774d6d
  chmod 644 /opt/tools/godot/COPYRIGHT.txt
  render_record_binary godot 4.7.2-stable MIT "$godot_url" /opt/tools/bin/godot

  rm -rf "$w"
}

wave2_godot_check() {
  # The binary runs headless as the worker's user and reads its own version; interactive.play's Godot case in the tool
  # smoke plays a game with it. cli_tools' own check runs the GDScript loop and Movie Maker where cli_tools is carried.
  light_run w2-godot "v=\$(/opt/tools/bin/godot --headless --version 2>/dev/null | tail -n 1); case \"\$v\" in 4.7.2.stable*) printf '{\"wave2\": \"godot\", \"tool\": \"godot\", \"version\": \"%s\"}\\n' \"\$v\" ;; *) echo \"godot reports \$v\" >&2; exit 1 ;; esac"
}
