#!/usr/bin/env bash
# The runner container's entry point (Containerfile).
#
#   entrypoint.sh register      registers this runner once, from RUNNER_TOKEN (an org registration token) and
#                               RUNNER_NAME, and keeps its registration on the /identity volume
#   entrypoint.sh               runs the registered runner until it stops
#
# The registration is kept outside the container, so a new container (a restart, a rebuilt image) is the same
# runner: the token is needed once, at setup, never while it runs.

set -euo pipefail

ORG_URL=https://github.com/Imrsv-tools
FILES=(.runner .credentials .credentials_rsaparams)
cd "$HOME/actions-runner"

if [ "${1:-}" = register ]; then
  : "${RUNNER_TOKEN:?RUNNER_TOKEN: a registration token (gh api -X POST orgs/Imrsv-tools/actions/runners/registration-token)}"
  : "${RUNNER_NAME:?RUNNER_NAME: the name of the runner}"
  if [ -f /identity/.runner ]; then
    echo "already registered: $(jq -r .agentName /identity/.runner)"
    exit 0
  fi
  # --no-default-labels: no workflow outside this group's repository can ask for it by self-hosted/Linux/X64
  ./config.sh --unattended --url "$ORG_URL" --token "$RUNNER_TOKEN" --name "$RUNNER_NAME" \
    --runnergroup matter-library --labels matter-library --no-default-labels --work _work
  cp "${FILES[@]}" /identity/
  echo "registered $RUNNER_NAME"
  exit 0
fi

if [ ! -f /identity/.runner ]; then
  echo "not registered: run the container once with the argument register (setup-runner.sh)" >&2
  exit 1
fi
cp "${FILES[@]/#//identity/}" .
exec ./run.sh
