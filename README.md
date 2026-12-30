# Spindle

## [▶ Open the app](https://ymanda123.github.io/spindle/)

https://ymanda123.github.io/spindle/

A record-player app for Spotify. Songs appear as vinyl or DVDs. Tap one and it drops on the deck, then it tips flat with a small 3D figure of the artist turning on it, until you pause. There are 63 artists so far (Kanye West has a second figure that comes out only for the album Donda and its songs); anyone else gets the song's cover standing on the disc. To choose a different figure for a song, tap the visuals button.

No server is needed: `index.html` holds the whole app. To change it, edit `page.html`, `style.css`, `config.js` or `js/`, then run `npm install --no-save esbuild && node build.mjs`.

## Put it online
Upload this folder to any static host with https (Netlify, Cloudflare Pages, Vercel, GitHub Pages).
To run it on a computer instead: `python3 -m http.server 5173 --bind 127.0.0.1`, then open http://127.0.0.1:5173/ (Spotify rejects `localhost`).

## Search and play straight away
The Free songs tab searches Audius, an open service for independent artists, and plays full songs with no account or key. Chart hits are mostly not on it.

## Connect Spotify
1. At https://developer.spotify.com/dashboard create an app and tick **Web API** and **Web Playback SDK**. The account needs Premium.
2. Open your copy of the app, tap Settings, and add the redirect address it shows to the Spotify app.
3. Paste the Client ID and connect. The Client Secret is not used.

To let someone else use it, add them under User Management in the dashboard (five people at most, besides you).

## SoundCloud
Paste a link to a song, playlist or profile and it plays through SoundCloud's own embedded player, which stays on screen. Searching SoundCloud by name needs an Artist Pro plan and a secret key, which a page like this can't hold safely.

## Rules worth knowing
- Spotify's Developer Policy bars timing recordings to visual media. The scenes here are ambient and not timed to the song.
- Spotify allows non-commercial use only at this tier.
- Covers are shown whole and unaltered. Disc labels are drawn from the cover's colours.

## Files
`js/spotify.js` sign-in, library, playback · `js/audius.js` free songs · `js/soundcloud.js` SoundCloud links · `js/mood.js` choosing a scene · `js/visuals.js`, `js/scenes.js` and `js/ps2.js` the visuals (the last is the 3D game worlds) · `js/statue.js` the disc and the artist figures (add an artist in `FIGURES` and `FIG`) · `js/demo.js` sample records · `js/main.js` the interface

## Artist figures

`figures/` holds one file per artist, loaded only when needed. Michael Jackson and Lana Del Rey are 3D models made from a picture (`tools/figures/from_picture/`); the rest are built figures, not exact likenesses. `js/figure.js` loads and draws them, `js/figures.js` lists them, and `tools/figures/` makes them: add an artist to `artists.py`, then run `python make.py <id>` and `python index.py` (needs `bpy`, `numpy`, `scipy`, `pillow`, and `AVATAR_ASSETS` pointing at the VRM Avatar Maker's `web/assets/`).

Base body, garments and textures: [MakeHuman](http://www.makehumancommunity.org/) (CC0), as packaged by [VRM Avatar Maker](https://github.com/ffunch/vrm-avatar-maker) (MIT). The face shapes in `tools/figures/targets/` are MakeHuman's own (CC0).

## Customize the figures

[The figure editor](https://ymanda123.github.io/spindle/editor.html) reshapes any figure with sliders and touch, shows a reference picture beside it, and adds objects from lines of code. [CUSTOMIZE.md](CUSTOMIZE.md) has the steps and every word the lines understand. `my-figures.txt` holds the changes for every device; the editor can also save them on one device only (localStorage, which wins over the file). `js/shape.js` does the work in both the app and the editor, `js/glb.js` reads 3D files, and `js/rigs.js` says where the face and joints are (made by `tools/figures/rigs/`; a new or changed figure needs new marks there). `editor.html` is built from `editor-page.html` and `js/editor.js` by `build.mjs`.

## Queue and background play

`js/main.js` owns the queue (`S.queue`, `S.idx`); players only play what they're handed and call `onEnded` when a song finishes. Closing the full-screen view leaves the song on, with a small player under the collection. Spotify gets up to 10 songs before and 40 from the current one, so its own lock screen buttons work, and is handed the new order after a change. On iPhones the Free songs player loops the song and treats the jump back to the start as its end, because iOS won't start another song once one has fully ended with the phone locked.

## Light on the phone

- Nothing is installed or saved for offline use. The app stores only small settings; the browser's own cache holds what it downloaded.
- Figures are packed by `tools/figures/slim.py`, load only when their artist plays, and only one picture is on the graphics chip at a time.
- The battery saver is on for phones and can be switched off in Settings (`saver` in `js/visuals.js`, "battery" in `js/main.js`). It draws at 2 dots per point instead of 3, uses a plainer mesh for the shadow and reflection of heavy figures, and drops from 30 to 20 pictures a second after 20 seconds without a touch. After 3 minutes without a touch the screen goes black and nothing is drawn while the song plays on; for Free songs, and Spotify playing on another device, the phone may then switch its screen off too. SoundCloud is left out, because its player has to stay in sight.
- Phones draw 30 pictures a second. A few seconds after a pause the drawing stops and the screen may sleep; when the full screen closes or the app is hidden, drawing stops at once and the large buffers are freed after 5 seconds. The sound goes on.

## On a computer

`fit()` in `js/statue.js` aims and zooms the camera so the whole disc and the whole figure stay between the top buttons and the controls, whatever the window size or the figure's height. It runs whenever the window is wider than an upright phone. `js/main.js` tells it how tall the controls are.
