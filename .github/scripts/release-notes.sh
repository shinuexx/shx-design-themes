#!/usr/bin/env bash
# Prints release notes for VERSION from the themes' CHANGELOG.md files.
#   release-notes.sh VERSION "Title=path/CHANGELOG.md" [...]
# Each changelog contributes its "## [VERSION]" section (for X.Y.Z-rc.N also "## [X.Y.Z]"), or a note that
# the section is missing. With more than one changelog every part gets a "## Title" heading.
set -euo pipefail

version=$1
shift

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
    echo "::warning::$file has no '## [$version]' section" >&2
    body="_No changelog entry for $version._"
  fi
  if [ $# -gt 1 ]; then
    printf '## %s\n\n' "$title"
  fi
  printf '%s\n\n' "$(printf '%s' "$body" | sed -e '/./,$!d')"
done

# shellcheck disable=SC2016 # backticks are Markdown, not a command
echo 'Verify downloads with `sha256sum -c SHA256SUMS`.'
