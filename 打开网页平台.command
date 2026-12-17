#!/bin/zsh
set -eu
project_dir="${0:A:h}"
cd "$project_dir"
py=""
for candidate_python in "$project_dir/.venv/bin/python" "$project_dir/venv/presentation/bin/python" /opt/homebrew/bin/python3 /usr/local/bin/python3 "$(command -v python3 || true)"; do
  if [[ -x "$candidate_python" ]] && "$candidate_python" -c 'import sys; raise SystemExit(sys.version_info < (3, 12))' 2>/dev/null; then
    py="$candidate_python"
    break
  fi
done
if [[ -z "$py" ]]; then
  print '请先按 README 准备 Python 3.12 或更新版本。网页入口不需要安装 Textual。'
  read '?按回车退出'
  exit 1
fi
browser_settings="$project_dir/runs/web-local/settings.json"
print '本地网页即将打开。请保留这个服务窗口；关闭网页不会丢失记录。'
caffeinate -i "$py" -m agent_lab.web.server --root "$project_dir/runs/web-local" --settings "$browser_settings" --open-browser "$@"
