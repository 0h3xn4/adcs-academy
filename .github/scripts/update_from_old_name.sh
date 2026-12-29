#!/usr/bin/env bash
# Update test of the desktop app: version 0.29.0 had another name (gnclab).
#
#   update_from_old_name.sh <new installer (.exe or .deb)>
#
# Installs 0.29.0 from its release, starts it, works in it like a learner,
# installs the new version over it, starts that, and checks that
# - there is one app, not two, and nothing of the old one is left;
# - the course folder has the new name, with progress, code, notebooks and
#   display settings as they were.
# Runs on GitHub's Windows and Ubuntu runners (git bash, bash): it changes the
# computer that it runs on.
set -euo pipefail
export MSYS_NO_PATHCONV=1

NEW=$1
OLD_VERSION=0.29.0
RELEASE=https://github.com/0h3xn4/adcs-academy/releases/download/v$OLD_VERSION
WORK=$(mktemp -d)

fail() { echo "FAILED: $*" >&2; exit 1; }
ok() { echo "ok: $*"; }
gone() { [ ! -e "$1" ] || fail "$1 still exists"; ok "gone: $1"; }

if [ "$RUNNER_OS" = Windows ]; then
  WORK=$(cygpath -m "$WORK")     # C:/..., for programs of Windows such as its curl
  folder() { cygpath -u "$(powershell -NoProfile -Command "[Environment]::GetFolderPath('$1')" | tr -d '\r')"; }
  DOCS=$(folder MyDocuments) LOCAL=$(folder LocalApplicationData) ROAMING=$(folder ApplicationData)
  MENU=$(folder Programs) DESKTOP=$(folder DesktopDirectory)
  native() { cygpath -w "$1"; }
  OLD_APP="$LOCAL/gnclab/gnclab-desktop.exe" NEW_APP="$LOCAL/ADCS Academy/adcs-academy-desktop.exe"
  OLD_SETTINGS="$ROAMING/io.github.gnclab.desktop" NEW_SETTINGS="$ROAMING/io.github.adcs-academy.desktop"
  # The gnclab.cmd of 0.29.0 does not work (a path that the command prompt cannot open).
  OLD_COMMAND=("$LOCAL/gnclab/python/python.exe" -m gnclab.cli) NEW_COMMAND=adcs-academy.cmd
  RUN=()
  curl -sSfL -o "$WORK/old.exe" "$RELEASE/ADCS-Academy_${OLD_VERSION}_x64-setup.exe"
  cp "$NEW" "$WORK/new.exe"
  install() { "$WORK/$1.exe" /S; }
else
  # Ubuntu's desktop has this file; the runner does not.
  mkdir -p "$HOME/.config" "$HOME/Documents"
  echo 'XDG_DOCUMENTS_DIR="$HOME/Documents"' > "$HOME/.config/user-dirs.dirs"
  DOCS="$HOME/Documents"
  native() { echo "$1"; }
  OLD_APP=/usr/bin/gnclab-desktop NEW_APP=/usr/bin/adcs-academy-desktop
  OLD_SETTINGS="$HOME/.config/io.github.gnclab.desktop" NEW_SETTINGS="$HOME/.config/io.github.adcs-academy.desktop"
  OLD_COMMAND=(./.gnclab/bin/gnclab) NEW_COMMAND=adcs-academy
  RUN=(xvfb-run -a)
  curl -sSfL -o "$WORK/old.deb" "$RELEASE/ADCS-Academy_${OLD_VERSION}_amd64.deb"
  cp "$NEW" "$WORK/new.deb"
  install() { sudo apt-get install -y "$WORK/$1.deb"; }
fi

# Start an app in smoke mode: it loads the home screen, writes a report and quits.
start() {   # <app> <variable prefix> <report>
  local rc=0
  env "$2_DESKTOP_SMOKE=$(native "$WORK/$3")" \
    python -c "import subprocess, sys; sys.exit(subprocess.run(sys.argv[1:], timeout=600).returncode)" \
    "${RUN[@]}" "$(native "$1")" || rc=$?
  head -c 600 "$WORK/$3" || true; echo
  grep -q "^OK home screen loaded" "$WORK/$3" || fail "$1 did not start (exit $rc)"
  ok "started $1"
}

echo "== version $OLD_VERSION"
install old
[ -f "$OLD_APP" ] || fail "no $OLD_APP"
start "$OLD_APP" GNCLAB old.txt
OLD_COURSE="$DOCS/gnclab" COURSE="$DOCS/ADCS-Academy"
[ -d "$OLD_COURSE/notebooks/m01" ] || fail "no course folder $OLD_COURSE"

echo "== a learner works in it"
# The launcher of 0.29.0 needs these; the app sets them for its terminals.
export GNCLAB_ROOT GNCLAB_PROGRESS_DIR
GNCLAB_ROOT=$(native "$OLD_COURSE") GNCLAB_PROGRESS_DIR=$(native "$OLD_COURSE/progress")
(cd "$OLD_COURSE" && "${OLD_COMMAND[@]}" goal 95)
(cd "$OLD_COURSE" && "${OLD_COMMAND[@]}" check m01.L1 > "$WORK/check.txt" 2>&1) || true
grep -q "m01.L1: 0/" "$WORK/check.txt" || fail "check of $OLD_VERSION: $(cat "$WORK/check.txt")"
python - "$(native "$OLD_COURSE")" <<'PY'
import json, sys
from pathlib import Path
root = Path(sys.argv[1])
with open(root / "workspace/m01_attitude.py", "a", encoding="utf-8") as f:
    f.write("\nMY_OWN_LINE = 42\n")
nb = root / "notebooks/m01/L1_frames_and_dcms.ipynb"
data = json.loads(nb.read_text(encoding="utf-8"))
data["cells"].append({"cell_type": "code", "id": "mine", "metadata": {}, "execution_count": None,
                      "outputs": [], "source": "import gnclab\nprint(gnclab.__version__)"})
nb.write_text(json.dumps(data), encoding="utf-8")
(root / ".gnclab/ui.json").write_text('{"zoom": 1.2}', encoding="utf-8")
PY
cp "$OLD_COURSE/progress/state.json" "$WORK/state.json"
cp -r "$OLD_COURSE/lessons" "$WORK/old-lessons"

unset GNCLAB_ROOT GNCLAB_PROGRESS_DIR

echo "== the new version"
install new
[ -f "$NEW_APP" ] || fail "no $NEW_APP"
gone "$OLD_APP"
if [ "$RUNNER_OS" = Windows ]; then
  gone "$LOCAL/gnclab"
  gone "$MENU/gnclab.lnk"
  gone "$DESKTOP/gnclab.lnk"
  [ -f "$MENU/ADCS Academy.lnk" ] || fail "no Start menu entry"
  [ -f "$DESKTOP/ADCS Academy.lnk" ] || fail "no desktop entry"
  KEYS=$(reg query 'HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall')
  echo "$KEYS"
  if grep -qi gnclab <<< "$KEYS"; then fail "Windows still lists the old program"; fi
  grep -q 'Uninstall\\ADCS Academy' <<< "$KEYS" || fail "Windows does not list the new program"
else
  if dpkg-query -W -f '${Status}' gnclab 2>/dev/null | grep -q "ok installed"; then fail "the old package is installed"; fi
  dpkg-query -W -f '${Package} ${Version} ${Status}\n' adcs-academy | grep "ok installed" || fail "no package adcs-academy"
  gone /usr/lib/gnclab
  ls /usr/share/applications
  [ "$(grep -lEi 'gnclab|adcs' /usr/share/applications/*.desktop | wc -l)" -eq 1 ] || fail "not exactly one menu entry"
  grep -h '^Name=' /usr/share/applications/*DCS* | grep -qx 'Name=ADCS Academy' || fail "menu entry has another name"
fi
start "$NEW_APP" ADCS_ACADEMY new.txt

echo "== the learner's files"
gone "$OLD_COURSE"
gone "$COURSE/.gnclab"
gone "$OLD_SETTINGS"
[ -f "$NEW_SETTINGS/settings.json" ] || fail "no settings in $NEW_SETTINGS"
cat "$NEW_SETTINGS/settings.json"
grep -q ADCS-Academy "$NEW_SETTINGS/settings.json" || fail "the settings name another course folder"
cmp "$WORK/state.json" "$COURSE/progress/state.json" || fail "the progress changed"
python - "$(native "$COURSE")" <<'PY'
import json, sys
from pathlib import Path
root = Path(sys.argv[1])
ws = (root / "workspace/m01_attitude.py").read_text(encoding="utf-8")
assert ws.endswith("\nMY_OWN_LINE = 42\n") and "adcs-academy check m01.L1" in ws and "gnclab" not in ws
nb = json.loads((root / "notebooks/m01/L1_frames_and_dcms.ipynb").read_text(encoding="utf-8"))
assert nb["cells"][-1]["source"] == "import adcs_academy\nprint(adcs_academy.__version__)", nb["cells"][-1]
assert "gnclab" not in json.dumps(nb)
assert json.loads((root / ".adcs-academy/ui.json").read_text(encoding="utf-8"))["zoom"] == 1.2
saved = list((root / "backup").glob("*_old-name/workspace/m01_attitude.py"))
assert len(saved) == 1 and "gnclab check" in saved[0].read_text(encoding="utf-8")
print("ok: code, notebook, display settings, backup")
PY
cd "$COURSE"
"./.adcs-academy/bin/$NEW_COMMAND" lessons | tee "$WORK/lessons.txt"
# The new name alone is no change; a lesson with another text than in 0.29.0 is one.
python - "$(native "$WORK/old-lessons")" "$(native "$COURSE/lessons")" "$(native "$WORK/lessons.txt")" <<'PY'
import re, sys
from pathlib import Path
old, new, printed = map(Path, sys.argv[1:])
def text(path):
    return re.sub("adcs-academy|adcs_academy|gnclab", "NAME", path.read_text(encoding="utf-8"))
both = [p.relative_to(old) for p in sorted(old.glob("m*/L*.md")) if (new / p.relative_to(old)).is_file()]
assert len(both) > 40, both
expected = {p.with_suffix("").as_posix() for p in both if text(old / p) != text(new / p)}
listed = set(re.findall(r"notebooks/(m\d\d/L\w+)\.ipynb", printed.read_text(encoding="utf-8")))
assert listed == expected, f"wrong: {sorted(listed ^ expected)}"
print(f"ok: {len(listed)} lessons with a new text, {len(both) - len(listed)} notebooks up to date")
PY
"./.adcs-academy/bin/$NEW_COMMAND" status > "$WORK/status.txt"
head -n 8 "$WORK/status.txt"
"./.adcs-academy/bin/$NEW_COMMAND" goal | grep 95 || fail "the weekly goal is lost"
echo "ALL OK: one app, and everything of the learner is there"
