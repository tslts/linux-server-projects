#!/usr/bin/env bash
set -Eeuo pipefail

# define deployment paths
REPO_DIR="${HOME}/linux-server-projects"
SOURCE_DIR="${REPO_DIR}/week5"
APP_DIR="/var/www/production/viikko5"
SERVICE_NAME="viikko5"

# ensure the script runs from the repository root
cd "${REPO_DIR}"

# verify that the source directory exists
if [[ ! -f "${SOURCE_DIR}/app.py" ]]; then
    echo "error: app.py not found in ${SOURCE_DIR}" >&2
    exit 1
fi

# create the production directory
mkdir -p "${APP_DIR}"

# copy application files without development artifacts
rsync -a --delete \
    --exclude='.venv/' \
    --exclude='venv/' \
    --exclude='__pycache__/' \
    --exclude='.pytest_cache/' \
    --exclude='.ruff_cache/' \
    --exclude='tests/' \
    --exclude='.git/' \
    --exclude='week5.html' \
    "${SOURCE_DIR}/" "${APP_DIR}/"

# create the production virtual environment if needed
if [[ ! -x "${APP_DIR}/.venv/bin/python" ]]; then
    python3 -m venv "${APP_DIR}/.venv"
fi

# install application dependencies
"${APP_DIR}/.venv/bin/python" -m pip install --upgrade pip
"${APP_DIR}/.venv/bin/python" -m pip install -r "${APP_DIR}/requirements.txt"

# reload systemd and restart the application
sudo systemctl daemon-reload
sudo systemctl enable "${SERVICE_NAME}"
sudo systemctl restart "${SERVICE_NAME}"

# verify that the service is running
sudo systemctl --no-pager --full status "${SERVICE_NAME}"
