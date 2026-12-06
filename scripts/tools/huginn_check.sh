#!/usr/bin/env bash
# Offline installation receipt for Huginn.
set -euo pipefail

root="${HUGINN_DIR:-/opt/huginn}"
receipt="$root/.git/openclaw-huginn-ready"
[[ -d "$root/.git" && ! -L "$root" && ! -L "$root/.git" && ! -L "$receipt" ]]

receipt_data() {
  local asset gem commit
  local has_gem=0
  [[ -f "$root/.env" && ! -L "$root/.env" && -s "$root/Gemfile.lock" && -f "$root/config/application.rb" ]] || return 1
  for gem in "$root"/vendor/bundle/ruby/*/specifications/rails-*.gemspec; do
    [[ -s "$gem" ]] && has_gem=1
  done
  ((has_gem)) || return 1
  commit="$(git -C "$root" rev-parse --verify HEAD)" || return 1
  for asset in "$root"/public/assets/.sprockets-manifest-*.json "$root"/public/assets/manifest.json; do
    [[ -s "$asset" && ! -L "$asset" ]] || continue
    printf 'huginn-v1 %s\n' "$commit"
    sha256sum -- "$root/Gemfile.lock" "$asset"
    return
  done
  return 1
}

if [[ "${1:-}" == --record ]]; then
  data="$(receipt_data)"
  temporary="$(mktemp "$root/.git/openclaw-huginn-ready.XXXXXX")"
  trap 'rm -f -- "$temporary"' EXIT
  printf '%s\n' "$data" >"$temporary"
  mv -T -- "$temporary" "$receipt"
else
  [[ -f "$receipt" ]] && data="$(receipt_data)" && [[ "$data" == "$(cat -- "$receipt")" ]]
fi
