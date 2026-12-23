#!/bin/sh
# Downloads the openly licensed textbook source. Not committed to git.
set -e
cd "$(dirname "$0")/.."
dest=data/sources/openstax-finance
[ -d "$dest" ] || GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 https://github.com/openstax/osbooks-principles-finance "$dest"
