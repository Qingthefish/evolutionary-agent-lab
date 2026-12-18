#!/bin/zsh
set -eu
project_dir="${0:A:h}"
cd "$project_dir"
platform_python="$project_dir/.venv/bin/python"
if [[ ! -x "$platform_python" ]] || ! "$platform_python" -c "import textual" 2>/dev/null; then
  platform_python="$project_dir/venv/presentation/bin/python"
fi
if [[ ! -x "$platform_python" ]] || ! "$platform_python" -c "import textual" 2>/dev/null; then
  print '运行环境尚未准备，请先阅读 docs/platform-operation.md。'
  read '?按回车退出'
  exit 1
fi
settings="$project_dir/runs/local-platform/settings.json"
if [[ ! -f "$settings" ]]; then
  settings="$project_dir/runs/web-local/settings.json"
fi
caffeinate -i "$platform_python" "$project_dir/scripts/classroom.py" --session-root "$project_dir/runs/local-platform" --settings "$settings" menu "$@"
