#!/bin/sh
# Chromium for bb-video's renderer in this container: running as root needs --no-sandbox.
exec /opt/pw-browsers/chromium --no-sandbox "$@"
