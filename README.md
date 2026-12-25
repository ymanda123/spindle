# Spindle

A record-player app for Spotify. Songs appear as vinyl or DVDs. Tap one and it drops on the deck, then its music video or a matching scene fills the screen.

There is no build step and no server: it is plain HTML, CSS and JavaScript.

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

## YouTube
Paste any YouTube link in the search box and it plays in the app, with no account or Premium. To search by name, enable **YouTube Data API v3** in Google Cloud, create an API key, restrict it to your site's address, and paste it in Settings (100 searches a day). The same key finds music videos for Spotify songs.

## Rules worth knowing
- Spotify's Developer Policy bars timing recordings to visual media and combining Spotify with another service's content. The scenes here are ambient and not timed to the song, and a YouTube video replaces Spotify's sound instead of sitting under it, but the video feature still doesn't fit the policy's wording. Keep it a private, personal app.
- Spotify allows non-commercial use only at this tier.
- Spotify covers are shown whole and unaltered, as its design rules ask. Disc labels are drawn from the cover's colours.

## Files
`js/spotify.js` sign-in, library, playback · `js/youtube.js` finding and playing videos · `js/mood.js` choosing a scene · `js/visuals.js` the eight scenes · `js/demo.js` sample records · `js/main.js` the interface
