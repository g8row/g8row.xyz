# g8row.xyz

personal site. static html, one css file, one small script, self-hosted fonts. no framework, no node.

```
site/                   what gets deployed
  index.html            generated from tools/index.tpl.html, don't edit by hand
  favicon.svg
  assets/site.css       tokens at the top, then layout and components
  assets/site.js        hero ascii field, bench animation, card pointer light, live github numbers,
                        the work demos you can press (optional, ~9 KB gz)
  assets/g8row.tokens.dark.css   tokens + fonts from the design system (copied by build.py)
  assets/fonts/         geist + geist mono, latin subsets (woff2)
tools/
  index.tpl.html        the page source: edit this
  lastfm.py             writes the listening data (run from cron on the server; needs LASTFM_API_KEY)
  lastfm.json           the last.fm snapshot baked into the page
  build.py              fills in m3 shape paths, the baked hero frame, the tablet pen + frame-time svg, the bench board and the ascii background shapes
deploy/
  g8row.xyz.conf        nginx vhost for the homelab (certbot adds tls)
  deploy.sh             rsync site/ to the server from a laptop
  autodeploy.sh         deploy on push: cron on the server pulls main and syncs site/
```

## edit, build, preview

```sh
git submodule update --init      # once: vendor/design, the g8row design system (tokens + fonts)
python3 tools/build.py
python3 -m http.server 8765 --directory site
```

`build.py` copies `g8row.tokens.dark.css` and the fonts from `vendor/design/dist/` into `site/assets/`. it also stamps
the css and js urls with a hash of their content (`site.css?v=…`): assets are cached for an hour, so without it a
deploy could pair new html with an old stylesheet. always build after editing anything in `site/assets/`. to move to
a newer release of the design system: `git -C vendor/design checkout v1.x.y`, build, commit both.

## deploy

pushing to `main` deploys. on the server a cron job runs `deploy/autodeploy.sh` every minute: when `origin/main`
moved it fast-forwards `~/Documents/g8row.xyz` and rsyncs `site/` into `/var/www/g8row.xyz`. `site/` is committed
already built, so the server never builds.

```sh
# on the server, once
mkdir -p ~/.cache
( crontab -l 2>/dev/null; echo '* * * * * $HOME/Documents/g8row.xyz/deploy/autodeploy.sh >> $HOME/.cache/g8row-deploy.log 2>&1' ) | crontab -
```

to deploy from a laptop instead (one-time server setup is in the header of `deploy/deploy.sh`):

```sh
./deploy/deploy.sh
```

## github numbers

the stars and repo counts (own repos, forks excluded) come from `tools/github.py`. `tools/github.json` is the
snapshot baked into the page; on the server cron refreshes `/var/www/g8row.xyz/github.json` hourly and `site.js`
swaps it in. no token needed (one api call per hour).

```sh
( crontab -l 2>/dev/null; echo '17 * * * * python3 $HOME/Documents/g8row.xyz/tools/github.py /var/www/g8row.xyz/github.json' ) | crontab -
```

## listening (last.fm)

the page ships with a snapshot from `tools/lastfm.json` (now playing, recent, top artists, six genres from the top artists' last.fm tags). on the server, cron refreshes `/var/www/g8row.xyz/lastfm.json`
and the page swaps it in, so the api key never reaches the browser. get a key at https://www.last.fm/api/account/create, then:

```sh
echo 'LASTFM_API_KEY=...' > ~/.config/lastfm.env && chmod 600 ~/.config/lastfm.env
( crontab -l 2>/dev/null; echo '*/2 * * * * set -a; . $HOME/.config/lastfm.env; python3 $HOME/Documents/g8row.xyz/tools/lastfm.py /var/www/g8row.xyz/lastfm.json' ) | crontab -
```

deploys exclude `lastfm.json` (and `github.json`) so they don't wipe them.

## design

- structure (cloudflare): 1px rules, dashed rails, square marks where lines meet, dotted ground.
- objects (material 3 expressive, from centuryplay): rounded containers, pills, shape icons, the wavy progress bar.
- background: ascii-shaded m3 shapes inside faint construction lines behind each section heading.
- light (vercel): glow behind the hero, inset highlights, a soft light that follows the pointer on cards.
- layout (nothing): full-screen hero with the name as the biggest thing on the page; full-width rows that alternate left and right.
- colour: greys plus one accent, centuryplay blue `#a8c7fa`.
- system: every colour, font and radius comes from the [g8row design system](https://github.com/g8row/design)
  (`vendor/design`); `site.css` only aliases the tokens (`--bg: var(--g-bg)`), so the site, pocketdeck and
  new projects change together.
- the work visuals can be pressed: pick a centuryplay speaker, draw on the pad, record on equip-1, use the deck.

## budget

| | target | now |
|---|---|---|
| html + css + js | < 36 KB gzip | 34.6 KB (was < 30 KB until the interactive work demos) |
| fonts | 2 families | 58 KB latin (3 files); 28 KB cyrillic, never loaded on this english page |
| javascript required | 0 | 0 (hero and bench render a static frame without it) |
| animations | transform / opacity / text only | yes; paused off-screen, still under reduced motion |
