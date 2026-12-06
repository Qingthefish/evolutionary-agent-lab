#!/bin/zsh
set -eu
project_dir="${0:A:h}"
cd "$project_dir"
platform_python="$project_dir/.venv/bin/python"
if [[ ! -x "$platform_python" ]]; then
  platform_python="$project_dir/venv/presentation/bin/python"
fi
if [[ ! -x "$platform_python" ]]; then
  print '运行环境尚未准备，请先阅读 docs/platform-operation.md。'
  read '?按回车退出'
  exit 1
fi
caffeinate -i "$platform_python" "$project_dir/scripts/classroom.py" menu "$@"
