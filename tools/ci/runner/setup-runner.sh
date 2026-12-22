#!/usr/bin/env bash
# setup-runner.sh — makes this Linux machine (the WSL2 Ubuntu of the Studio runners, or any Linux with podman and
# systemd) host the Matter Library's own CI runner: a container (Containerfile) run by a user of its own,
# matterlib-ci, as the systemd service matterlib-runner. Run as an admin user, from this repository's checkout:
#
#   bash tools/ci/runner/setup-runner.sh <registration-token>
#
#   registration-token   gh api -X POST orgs/Imrsv-tools/actions/runners/registration-token --jq .token
#                        (an org admin's; valid one hour; used once, to register)
#
# The runner joins the org's runner group matter-library, which only Matter-Library may use, with the one label
# matter-library. Safe to run again: it rebuilds the image from this checkout and restarts the service, keeping the
# registration and the caches (the volumes matterlib-identity and matterlib-cache).

set -euo pipefail

TOKEN="${1:?usage: $0 <registration-token>}"
CI_USER=matterlib-ci
IMAGE=localhost/matterlib-runner
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd /    # as_ci runs in the current folder, which matterlib-ci may not enter (an admin's home)

command -v podman >/dev/null || sudo apt-get install -y podman

# --- Its own user: the container runs code from a public repository, so it shares no user with anything else ---------
id "$CI_USER" >/dev/null 2>&1 || sudo useradd --create-home --shell /bin/bash "$CI_USER"
sudo loginctl enable-linger "$CI_USER"          # its runtime folder, without anyone logged in
CI_UID="$(id -u "$CI_USER")"
CI_HOME="$(getent passwd "$CI_USER" | cut -d: -f6)"
as_ci() { sudo -u "$CI_USER" -H env XDG_RUNTIME_DIR="/run/user/$CI_UID" "$@"; }

# Podman keeps cgroups itself and logs events to a file: started by a system service, it has no user systemd bus
# (Studio's setup-linux-runner.sh does the same for the Studio runners).
as_ci mkdir -p "$CI_HOME/.config/containers"
printf '[engine]\ncgroup_manager = "cgroupfs"\nevents_logger = "file"\n' \
  | as_ci tee "$CI_HOME/.config/containers/containers.conf" >/dev/null

# --- The image, from this checkout's Containerfile -------------------------------------------------------------------
sudo install -d -o "$CI_USER" -g "$CI_USER" "$CI_HOME/runner-image"
sudo install -o "$CI_USER" -g "$CI_USER" -m 644 "$HERE/Containerfile" "$CI_HOME/runner-image/Containerfile"
sudo install -o "$CI_USER" -g "$CI_USER" -m 755 "$HERE/entrypoint.sh" "$CI_HOME/runner-image/entrypoint.sh"
as_ci podman build --tag "$IMAGE" "$CI_HOME/runner-image"

# --- Registration, once: kept on the identity volume, so the service never holds a token -----------------------------
as_ci podman volume create --ignore matterlib-identity >/dev/null
as_ci podman volume create --ignore matterlib-cache >/dev/null
as_ci podman run --rm -e RUNNER_TOKEN="$TOKEN" -e RUNNER_NAME="$(hostname)-matterlib" \
  -v matterlib-identity:/identity "$IMAGE" register

# --- The service -------------------------------------------------------------------------------------------------------
# A listener that cannot reach GitHub for longer than its retries exits for good: systemd starts a new container 30 s
# later. Each start is a new container from the image: what jobs left in it (its work folder) goes with the old one.
sudo tee /etc/systemd/system/matterlib-runner.service >/dev/null <<UNIT
[Unit]
Description=The Matter Library's CI runner (a container; tools/ci/runner in Matter-Library)
Wants=network-online.target
After=network-online.target

[Service]
User=$CI_USER
Environment=XDG_RUNTIME_DIR=/run/user/$CI_UID
ExecStart=/usr/bin/podman run --rm --replace --name matterlib-runner \
  -v matterlib-identity:/identity -v matterlib-cache:/cache $IMAGE
ExecStop=/usr/bin/podman stop --time 30 matterlib-runner
Restart=always
RestartSec=30

[Install]
WantedBy=multi-user.target
UNIT
sudo systemctl daemon-reload
sudo systemctl enable matterlib-runner
sudo systemctl restart matterlib-runner      # a rerun's image is the one that runs

echo
echo "The runner $(hostname)-matterlib is up (systemctl status matterlib-runner). It takes the jobs of Matter-Library's"
echo "workflows that run on: matter-library."
