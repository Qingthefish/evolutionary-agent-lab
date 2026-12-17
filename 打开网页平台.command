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
  print 'Install Python 3.12 or later as described in README. The browser does not require Textual.'
  read '?Press Return to exit'
  exit 1
fi
browser_settings="$project_dir/runs/web-local/settings.json"
print 'Opening Agent Lab. Leave this window open. Closing the browser preserves your work.'
caffeinate -i "$py" -m agent_lab.web.server --root "$project_dir/runs/web-local" --settings "$browser_settings" --open-browser "$@"
