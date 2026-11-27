#!/bin/sh
# deploy on push. runs from cron on the server every minute: if origin/main moved, fast-forward this
# checkout and sync site/ into the web root. site/ is committed already built, so nothing builds here.
#   * * * * * $HOME/Documents/g8row.xyz/deploy/autodeploy.sh >> $HOME/.cache/g8row-deploy.log 2>&1
# a run that finds nothing new is silent. lastfm.json and github.json are written by cron, never synced.
set -eu
exec 9>"${TMPDIR:-/tmp}/g8row-deploy.lock"
flock -n 9 || exit 0
cd "$(dirname "$0")/.."
WEB=${WEB:-/var/www/g8row.xyz}
git fetch -q origin main
[ "$(git rev-parse HEAD)" = "$(git rev-parse origin/main)" ] && exit 0
git merge -q --ff-only origin/main
rsync -a --delete --exclude .DS_Store --exclude lastfm.json --exclude github.json site/ "$WEB/"
echo "$(date -Is) deployed $(git rev-parse --short HEAD) $(git log -1 --format=%s)"
