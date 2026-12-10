#!/bin/zsh
set -eu
project_dir="${0:A:h}"
exec /bin/zsh "$project_dir/打开网页平台.command" --inspect-only "$@"
