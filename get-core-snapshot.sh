#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-only
# Fetch exactly the historical Core build used by references #2-13.
# Does not install software, launch Core, or contact a database.
set -euo pipefail
release_url='https://github.com/AIGovDev/aigov-integrations/releases/download/core-repro-b5c898ec/aigov-core-repro-b5c898ec-linux-x86_64.tar.gz'
archive_sha='7739cb1479321c46a2e917a70e7c5353dde493d4fcdf0b4b587405719fbead2f'
binary_sha='1e22e22af1af6a5fcbd91b9b0c2cec72db2beb8570801353444b49a4990606c9'
wheel_sha='1fd76e29a0939eba7ef600a7da6c5d57838634b799087f737863550e4b25302f'
wheel_name='aigov_py-0.4.0rc1-py3-none-any.whl'
parent='.'
archive=''
usage() {
  printf 'Usage: %s [--parent EXISTING_DIRECTORY] [--archive LOCAL_SNAPSHOT_ARCHIVE]\n' "${0##*/}" >&2
}
while (($#)); do
  case "$1" in
    --parent) (($# >= 2)) || { usage; exit 2; }; parent="$2"; shift 2 ;;
    --archive) (($# >= 2)) || { usage; exit 2; }; archive="$2"; shift 2 ;;
    --help) usage; exit 0 ;;
    *) usage; exit 2 ;;
  esac
done
for tool in sha256sum tar mktemp; do
  command -v "$tool" >/dev/null || { echo "Missing prerequisite: $tool" >&2; exit 1; }
done
parent="$(cd -- "$parent" && pwd -P)"
dest="$(mktemp -d "$parent/aigov-core-b5c898ec.XXXXXX")"
cleanup() { rm -rf -- "$dest"; }
trap cleanup EXIT
if [[ -n "$archive" ]]; then
  cp -- "$archive" "$dest/snapshot.tar.gz"
else
  command -v curl >/dev/null || { echo 'Missing prerequisite: curl' >&2; exit 1; }
  curl --fail --location --silent --show-error --proto '=https' --proto-redir '=https' \
    --connect-timeout 15 --max-time 180 --output "$dest/snapshot.tar.gz" "$release_url"
fi
(
  cd -- "$dest"
  printf '%s  snapshot.tar.gz\n' "$archive_sha" | sha256sum -c - >&2
  # The pinned outer digest is checked BEFORE extraction.
  tar -xzf snapshot.tar.gz
  sha256sum -c SHA256SUMS >&2
  printf '%s  aigov_audit\n%s  %s\n' "$binary_sha" "$wheel_sha" "$wheel_name" | sha256sum -c - >&2
  test -x aigov_audit
  rm -- snapshot.tar.gz
)
trap - EXIT
printf '%s\n' "$dest"
