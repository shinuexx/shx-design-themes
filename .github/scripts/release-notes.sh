#!/usr/bin/env bash
# Prints release notes for VERSION from the themes' CHANGELOG.md files.
#   release-notes.sh [--check] VERSION "Title=path/CHANGELOG.md" [...]
# Each changelog contributes its "## [VERSION]" section (for X.Y.Z-rc.N also "## [X.Y.Z]"), or a note that
# the section is missing. With more than one changelog every part gets a "## Title" heading.
# --check prints nothing and fails if a changelog has no section for VERSION (run before a release is built).
set -euo pipefail

check=false
if [ "${1:-}" = --check ]; then
  check=true
  shift
fi
version=$1
shift
missing=0

section() { # file, heading version: the lines after "## [v]" up to the next "## [" heading
  awk -v v="$2" '
    index($0, "## [" v "]") == 1 { found = 1; next }
    found && /^## \[/ { exit }
    found { print }
  ' "$1"
}

for entry in "$@"; do
  title=${entry%%=*}
  file=${entry#*=}
  body=$(section "$file" "$version")
  if [ -z "${body//[$'\n\t ']/}" ] && [[ "$version" == *-rc.* ]]; then
    body=$(section "$file" "${version%%-rc.*}")
  fi
  if [ -z "${body//[$'\n\t ']/}" ]; then
    if [ "$check" = true ]; then
      echo "::error file=$file::$file has no '## [$version] - YYYY-MM-DD' section: add it on main before tagging" >&2
      missing=1
      continue
    fi
    echo "::warning::$file has no '## [$version]' section" >&2
    body="_No changelog entry for $version._"
  fi
  if [ "$check" = true ]; then
    continue
  fi
  if [ $# -gt 1 ]; then
    printf '## %s\n\n' "$title"
  fi
  printf '%s\n\n' "$(printf '%s' "$body" | sed -e '/./,$!d')"
done

if [ "$check" = true ]; then
  exit "$missing"
fi
# shellcheck disable=SC2016 # backticks are Markdown, not a command
echo 'Verify downloads with `sha256sum -c SHA256SUMS`.'
