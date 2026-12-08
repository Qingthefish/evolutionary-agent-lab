#!/bin/zsh
set -eu
project_dir="${0:A:h}"
cd "$project_dir"
py="$project_dir/.venv/bin/python"
if [[ ! -x "$py" ]]; then py="$project_dir/venv/presentation/bin/python"; fi
if [[ ! -x "$py" ]]; then
  print '请先按 README 准备 Python 环境。'
  read '?按回车退出'
  exit 1
fi
settings="$project_dir/runs/web-local/settings.json"
if [[ ! -f "$settings" ]]; then
  "$py" - <<'PY'
from pathlib import Path
from scripts.classroom import settings,write,PROJECT
source=PROJECT/'runs/presentation-local/settings.json'
config=settings(source)
config['credential_file']=str((PROJECT/config['credential_file']).resolve())
write(PROJECT/'runs/web-local/settings.json',config)
PY
fi
print '本地网页即将打开。请保留这个服务窗口；关闭网页不会丢失记录。'
caffeinate -i "$py" -m agent_lab.web.server --root "$project_dir/runs/web-local" --settings "$settings" --open-browser "$@"
