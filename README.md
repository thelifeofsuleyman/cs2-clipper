# RoundLatch

<p align="center">
  <img src="site/roundlatch.svg" alt="" width="64" height="64">
</p>

<p align="center"><strong>Automatic CS2 highlights and manual replays for Windows.</strong><br>
Review clips by match and round, trim the moment, and keep your library on your PC.</p>

<p align="center">
  <a href="https://github.com/thelifeofsuleyman/cs2-clipper/releases/latest"><img alt="Download latest release" src="https://img.shields.io/github/v/release/thelifeofsuleyman/cs2-clipper?label=latest%20release"></a>
  <a href="https://github.com/thelifeofsuleyman/cs2-clipper/releases"><img alt="Total downloads" src="https://img.shields.io/github/downloads/thelifeofsuleyman/cs2-clipper/total?label=downloads"></a>
  <a href="https://github.com/thelifeofsuleyman/cs2-clipper/actions/workflows/pages.yml"><img alt="Website deployment status" src="https://img.shields.io/github/actions/workflow/status/thelifeofsuleyman/cs2-clipper/pages.yml?branch=main&label=website"></a>
</p>

<p align="center">
  <a href="https://github.com/thelifeofsuleyman/cs2-clipper/releases/latest"><strong>Get RoundLatch for Windows</strong></a>
  · <a href="https://thelifeofsuleyman.github.io/cs2-clipper/">Setup guide</a>
  · <a href="https://github.com/thelifeofsuleyman/cs2-clipper/issues/new">Get help</a>
</p>

![RoundLatch clip library preview](docs/images/roundlatch-library-preview.png)

<p align="center"><em>Interface preview with sample clips; your library shows your own recordings.</em></p>

RoundLatch was previously released as Aegis Clipper. Existing installations can
upgrade in place and keep their settings, clip catalog, and recordings.

The latest release includes `RoundLatch-Setup.exe`, a portable ZIP, and
`SHA256SUMS.txt`. The installer adds a Start menu shortcut and can launch the
app when Windows starts. For the portable version, extract the ZIP and run
`RoundLatch.exe`.

## Trust, privacy, and Windows warnings

- **Local by default:** clips are saved on your PC in the folder shown under
  **Settings → Storage**. RoundLatch does not upload your videos unless you
  configure a sharing destination; automatic sharing is a separate setting.
- **You control diagnostics:** optional app-health counts stay on this PC until
  you copy and share them. Reports contain usage counts and timings, not videos.
- **Public project:** the source code and Windows release workflow are available
  in this repository. Releases are currently unsigned and have not been
  independently security-audited.
- **Download checks:** each release includes `SHA256SUMS.txt`. In PowerShell,
  run `Get-FileHash .\RoundLatch-Setup.exe -Algorithm SHA256` and compare its
  hash with the installer line in that file. This checks that the download
  matches the checksum published with the release; because both are hosted
  together, it does not independently verify the file's origin or integrity.
- **Windows may warn:** because the installer is unsigned, Windows can show an
  unknown-publisher or reputation warning. That warning does not verify whether
  a file is safe. Download only from the official Releases page, review the
  source, build workflow, and checksum if you need to assess it, and do not
  continue if you are unsure.

RoundLatch is community-maintained. To help, report a reproducible problem or
suggest a feature through [GitHub Issues](https://github.com/thelifeofsuleyman/cs2-clipper/issues).

## Record your first highlight

1. Open the app, select **Connect CS2** in the connection settings, and finish
   setup. The connection screen searches your Steam libraries for CS2.
2. Open CS2, or restart it if it was already running. The dashboard shows
   **CS2 connected** and **Replay buffer ready** when both are active.
3. Get a kill in a practice match. The clip appears in your library after
   the round ends in round-based modes. Use **Save replay** anytime the buffer is ready.
   In **Matches**, use **Merge round clips** to combine older automatic clips from the same round.
   Compatible recordings keep their original video frames. RoundLatch adjusts the audio
   and kill markers to the combined timeline and keeps the source clips.

The **Test a replay** card helps you connect CS2, assign and test a
shortcut, and play back a clip to check its picture and sound. Open **Settings
→ Test recording** to run the check again.

Choose **Run in background** when closing the window to keep clipping. The
tray icon reopens the library.

## What you can do

- Browse, search, rename, and favorite clips in the desktop library.
- Share to Telegram, Discord, or YouTube after connecting a destination in Settings.
- In **Settings → Recording**, **Prioritize game FPS** limits built-in capture
  to 30 fps and uses direct GPU capture at desktop resolution when available.
  Turn it off to use a fixed quality preset or enable automatic clip effects.
  If capture uses the CPU, the dashboard shows a warning. **Low impact** is
  the default for new installs: it captures at 24 fps, using direct GPU
  capture at desktop resolution when available or 540p on the software path.
  It skips highlight effects. Existing quality choices are kept.

<details>
<summary>More recording, storage, audio, and sharing controls</summary>

Automatic highlights keep the moments around each kill and cut longer gaps
between them. **Save replay** saves a continuous window of the configured length.
Automatic highlights skip Deathmatch by default. Change the mode filter in
**Settings → Highlights**, or turn them off for manual replays only. The manual
replay shortcut is off by default; enable it in **Settings → Recording**, choose
a key combination, and set the replay length. The tray and dashboard confirm
the save or show why it failed.

Use **Clip limits by match mode** to disable Premier, Competitive, or
Deathmatch highlights individually, or keep a set number of highest-kill
highlights per match. Stronger clips can replace weaker automatic clips.
Favorites, clips assigned to collections, and manual replays stay in the
library. Ranked highlights are available for manual sharing.

Use **Settings → Storage** to pick the folder for new clips. Sort the library by
**Largest first** to find clips taking up space. RoundLatch warns when the clip or
replay buffer drive has less than 2 GiB free.
Set a clip storage budget to limit new saves. Delete moves clips to **Recently
deleted**, where you can restore them or delete their videos to reclaim space.
Favorite clips are protected until you unfavorite them. In **Settings →
Storage**, use **Reconnect moved clips** to restore links to moved video files.
Use **Back up or restore the library** to save clip titles, favorites, tags,
and collections to a ZIP. Select **Include videos** to take your clips to
another PC.

Open a video and click a kill marker to jump to the action. Choose **Trim clip**
to set the start and end around it, preview the selection, and save a separate
video. Open **Matches** to review and share clips by match, map, and round.
Markers and match recaps appear on new clips with CS2 game updates.
Under **Settings → Highlights**, choose Standard, Competitive, or Custom footage
around each kill. Built-in capture joins complete segments and can retain a
little extra footage at each cut.
When built-in capture stops with CS2, RoundLatch tries to save any pending
highlight, even if the game closed before sending the round result. A clean
recorder shutdown also keeps the final partial segment. Leave RoundLatch open
and use **Save replay** within 30 seconds if you want a separate manual copy.

In **Share**, download the original or prepare a local MP4 copy for a 10 MB or
25 MB limit. Downloading a smaller copy keeps the original in your library.
In the trim editor, preview the selection and its estimated size, then export
only that selection with **Share selection**. If CS2 is active, copies that
need encoding go to **Matches → After-match exports**.
Use a clip’s **Edit collections** button to group it with related highlights.
In **Collections**, select clips, queue an export batch, and download its ZIP.
In **Matches**, select up to 12 clips and queue exports with a limit per clip.
The queue prepares copies after the match and waits if a new match starts.
With CS2 open and game updates unavailable, queued exports wait for CS2 to close.
In **Settings → Sharing**, turn off **Send automatic highlights** to keep
connected destinations available for manual sharing only.

**Compact recording** in Recording settings reduces bitrate for future built-in captures while keeping
their resolution and frame rate. The exact file size and detail depend on the scene.
Choose **Direct GPU only** in **Settings → Recording → Advanced capture quality**
to use desktop-resolution capture through a compatible NVENC or AMF encoder
at up to 30 FPS. If direct capture is unavailable, the dashboard reports the error.

In **Settings → Recording**, select **CS2 only** to capture game audio on Windows
11. Choose **Desktop audio** to capture sounds from the default playback device.
If you use OBS Studio, choose audio sources in OBS.

Enable **Capture only the CS2 window** to capture the game’s window and
pause when you switch away. Use borderless windowed mode if exclusive fullscreen
prevents Windows from capturing the game. The built-in audio controls show
playback levels, warn about silence or a changed default device, and can record
a short audio preview.

</details>

## Troubleshooting

| What you see | What to do |
| --- | --- |
| RoundLatch can't find CS2 | Open **Settings → Counter-Strike 2**, expand **Use a custom CS2 installation**, and enter the game's `cfg` folder. Select **Connect CS2**. |
| Waiting for game updates | Check the CS2 integration in Settings, restart the game, and enter a match. |
| Capture unavailable | Run **Settings → Test screen capture** and check **Activity** for errors. With OBS, start its Replay Buffer. |
| Where are my saved clips? | Open **Open clips folder** from the tray menu. The built-in library stores clips under `%APPDATA%\AegisClipper\clips`. |

To report recording issues, use **Activity → Copy recorder diagnostics**. The
report includes the capture mode, FPS target, and replay save outcomes for the
current session. It stays local until you share it and contains no account
details or file paths.

In **Activity → App health counts**, opt in to collect recorder start times,
clips saved, recording errors, and built-in capture frame counts on this PC.
The panel shows public release download counts from GitHub. You can copy a
local diagnostics report to share these counts.

## Check capture performance

Replay the same CS2 demo section with capture on and off to compare gameplay
FPS on your own PC. See the [benchmark method](docs/development.md#cs2-demo-benchmark).

Existing installs can use **Check for updates** in the dashboard.

## Development

The [download and setup site](site/index.html) is static HTML, CSS, and JavaScript. To preview
it from the repository root on Windows, run:

```powershell
python -m http.server 8765 --bind 127.0.0.1 --directory site
```

Open `http://127.0.0.1:8765/`.

### Website and deployment status

The public guide is hosted on GitHub Pages. A change to `site/` or the Pages
workflow on `main` starts a deployment automatically. The workflow summary
shows the live URL and source commit; the repository's **Deployments** tab
shows the published `github-pages` environment.

- [Open the website](https://thelifeofsuleyman.github.io/cs2-clipper/)
- [See website deployment runs](https://github.com/thelifeofsuleyman/cs2-clipper/actions/workflows/pages.yml)
- [See the GitHub Deployments tab](https://github.com/thelifeofsuleyman/cs2-clipper/deployments)
- [Read the Pages workflow](.github/workflows/pages.yml)

To publish manually, open **Actions → Publish website → Run workflow** and
select `main`. The website is static and does not receive clip files. Windows
installers remain in [GitHub Releases](https://github.com/thelifeofsuleyman/cs2-clipper/releases/latest).

[Run from source, run the tests, and build a release](docs/development.md).
Licensed under the [MIT License](LICENSE).
