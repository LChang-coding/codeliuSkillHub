#!/bin/sh
set -eu
hub=$(CDPATH= cd -P "$(dirname "$0")/.." && pwd)
source_dir="$hub/skills/poteto-mode"
skills_dir="${CODEX_HOME:-$HOME/.codex}/skills"
dest="$skills_dir/poteto-mode"

for name in poteto-mode codeliu-architecture codeliu-naming codeliu-frontend codeliu-clean-code; do
    test -f "$hub/skills/$name/SKILL.md" || { echo "缺少 $name/SKILL.md" >&2; exit 1; }
done
mkdir -p "$skills_dir"
if [ -L "$dest" ] && [ "$dest" -ef "$source_dir" ]; then
    echo "总控已连接到 $source_dir"
elif [ -e "$dest" ] || [ -L "$dest" ]; then
    echo "保留现有入口 ${dest}，请先检查它的来源。" >&2
    exit 1
else
    ln -s "$source_dir" "$dest"
    echo "已连接 $dest -> $source_dir"
fi
