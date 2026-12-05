# KingBlap Kodi Repository

Install individual add-ons from the KingBlap Kodi Repository, or install a complete public or private build with **KingBlap Wizard 1.0.86**. Builds are available for **Kodi 21.3** and **Kodi 22**.

Updated December 5, 2026.

**Kodi File Manager source:** https://kingblap.github.io/

[Install the repository](#install-the-repository) · [Public builds](#install-a-public-build) · [Private builds](#install-a-private-build) · [Contents](#what-is-included) · [Recent updates](#recent-updates) · [Downloads](#downloads)

## Current builds

| Kodi version on your device | Build | Build version | Bundled add-ons | Access |
| --- | --- | --- | --- | --- |
| Kodi 21.3 | Public | 1.0.36 | 64 | No private code required |
| Kodi 22 | Public | 1.0.36 | 64 | No private code required |
| Kodi 21.3 | Private | 1.0.64 | 87 | 16-digit private access code |
| Kodi 22 | Private | 1.0.77 | 87 | 16-digit private access code |

Choose the build for the **Kodi version installed on your device**, whether Kodi runs on Windows, Android/Fire TV, Linux, or macOS. The archives contain portable add-on files and settings; Kodi obtains device-specific native components, including IPTV Simple and InputStream components, from a compatible repository when available. Keep Kodi's official add-on repository enabled and allow Kodi to install dependencies. A package check cannot guarantee that every third-party service works on every device.

Public and private releases are separate. Public builds include the PC Kodi IPTV Simple playlist and guide profile plus bundled add-on API defaults from the October 24 backup. **Those URLs contain credentials, and the URLs and API defaults can be read by anyone who downloads a public ZIP.** Saved personal add-on profiles are omitted. Private builds include GIPTV and selected saved add-on settings and are distributed through the protected build service. Back up an existing Kodi setup before installing either type of build.

## Install the repository

### Add the source in Kodi File Manager

1. In Kodi, open **Settings → System → Add-ons** and enable **Unknown sources**. Accept Kodi's confirmation.
2. Return to **Settings → File Manager → Add source**.
3. Select **<None>**, enter https://kingblap.github.io/, and select **OK**.
4. Name the source **KingBlap Repo** and select **OK**.

Menu positions can vary by skin. Kodi documents its [File Manager](https://kodi.wiki/view/File_manager) and [Add-on manager](https://kodi.wiki/view/Add-on_manager).

### Install the repository and Wizard from Add-ons

1. Open **Add-ons → open box/package icon → Install from zip file → KingBlap Repo**.
2. Select **repository.kingblap-1.0.0.zip** and wait for the repository installed notification.
3. Open **Install from repository → KingBlap Kodi Repository → Program add-ons → KingBlap Wizard**.
4. Select **Install**, accept dependency prompts, and wait for the Wizard installed notification.
5. Open **Add-ons → Program add-ons → KingBlap Wizard**. The current Wizard version is **1.0.86**.

If you downloaded the repository ZIP to a computer, USB drive, or your device's Downloads folder, browse to that file from **Install from zip file** instead of using the File Manager source. The [Wizard 1.0.86 ZIP](https://kingblap.github.io/repo/zips/plugin.program.kingblapwizard/plugin.program.kingblapwizard-1.0.86.zip) can also be installed directly from the same Add-ons menu.

### Install individual add-ons

Open **Add-ons → open box/package icon → Install from repository → KingBlap Kodi Repository**. Select a category and add-on, then choose **Install**. Kodi will request dependencies needed on that device.

## Install a public build

1. Install or update **KingBlap Wizard 1.0.86** using the instructions above.
2. Open **Add-ons → Program add-ons → KingBlap Wizard → Public Builds**.
3. Select **Public KingBlap Build for Kodi 21.3 1.0.36 (download)** on Kodi 21.3, or **Public KingBlap Build for Kodi 22 1.0.36 (download)** on Kodi 22.
4. Review the installation notice and choose **Install build**.
5. Leave Kodi open while the Wizard downloads, checks, and installs the archive. The Wizard verifies the saved IPTV Simple playlist and guide sources, then asks Kodi to reload them. On Android/Fire TV, Kodi may close; reopen it after it exits.

The Wizard downloads the public build and verifies its SHA-256 checksum. Use **Install from zip file** for the repository or Wizard ZIP; install the full build from the Wizard's **Public Builds** menu.

The public build brings 64 portable add-on packages, Fire colors, the Massive font, and Xonfluence and weather settings. It also loads the PC Kodi IPTV Simple profile and its remote playlist and EPG URLs. Those URLs contain credentials and are publicly accessible to anyone who downloads the ZIP. Kodi installs the device-compatible PVR IPTV Simple client through its add-on repository; the public archive does not bundle native platform binaries. Each archive is for its matching Kodi major version: Kodi 21.3 or Kodi 22.

The October 24 public package includes Aliunde K19, Gratis Red, Scrubs V2, and their artwork support. The Wizard removes older add-ons omitted from that package, together with their matching saved settings. These include Absolution, C.O.S.M.O.S, Forge, The Gears, Genocide, Homelander, Loop TV/Guide, The Chains, Zoro, Xstream Pro, and OptiKlean. Back up any settings you want to keep before installing. The inventory below is the definitive list of bundled packages.

## Install a private build

The private build access code is separate from any IPTV username or password. Keep the code and private archives with their intended recipients.

1. Install or update **KingBlap Wizard 1.0.86** using the repository instructions above.
2. Open the Wizard's information page from **Add-ons → open box/package icon → My add-ons → Program add-ons → KingBlap Wizard**, then choose **Configure**.
3. Under **Private build access**, enter the **16-digit private build access code**. Leave **Build service URL** at its default unless you received a replacement address.
4. Open **Add-ons → Program add-ons → KingBlap Wizard → Private Builds**.
5. Select **Private KingBlap Build for Kodi 21.3 (1.0.64)** on Kodi 21.3, or **Private KingBlap Build for Kodi 22 (1.0.77)** on Kodi 22.
6. Review the notice about restoring saved add-on settings, choose **Install build**, and leave Kodi open until installation finishes. If the Wizard asks to reload IPTV Simple, accept the prompt. On Android/Fire TV, Kodi may close; reopen it after it exits.

The private releases are served through the protected Cloudflare build service. They contain selected saved profiles and may contain account settings and credentials. A private build can replace matching saved profiles on the device. Do not share the access code or private ZIPs.

The Cloudflare build listing points to private versions **1.0.64** and **1.0.77**, but an existing Kodi installation stays on its installed build until you select and install the matching version in the Wizard. Install after stopping playback, then reopen Kodi. The Wizard asks GIPTV to prepare a current guide before starting IPTV Simple on a fresh install. This first download may take several minutes. If the guide source is unavailable, the build still enables IPTV Simple and GIPTV retries later.

When applying these private builds, Wizard 1.0.86 removes the Forge and C.O.S.M.O.S video add-ons while retaining their saved profiles for recovery. It queues a reset of their stale Xonfluence shortcuts for the next Kodi start. It preserves the earlier installer fixes: Xonfluence shortcut restoration for remaining add-ons, interrupted-install recovery, and handling Kodi's first-time IPTV Simple Client prompt when Xonfluence reports an empty dialog heading. For a private update, it keeps an existing current guide that matches the playlist. On a first install with no valid guide, it tries to download the guide before starting IPTV Simple; the GIPTV instance remains enabled. The installer briefly pauses the PVR client while replacing its settings, then verifies it is enabled. IPTV Simple can reimport local files on its 120-minute timer. Kodi 22 also uses local-file change watching when its IPTV Simple version supports it. A timed import can briefly affect playback. Automatic prompt handling passed mock checks but has not been tested on a first-time device install. On Android/Fire TV, reopen Kodi after the Wizard closes it.

The Kodi 22 private build 1.0.74 completed installation on a Fire Stick using Wizard 1.0.83 after one manual Kodi prompt for the native IPTV Simple Client. All 89 packaged add-ons were enabled, IPTV Simple 22.6.4 was enabled, and Kodi loaded 9,689 channels with 50,917 guide entries. After a restart, IPTV Simple started automatically, Kodi reported 9,682 channels and 51,374 guide entries, and programme titles appeared. Kodi 21.3 has not had an Android installation test.

## What is included

| Feature | Public Kodi 21.3 | Public Kodi 22 | Private Kodi 21.3 | Private Kodi 22 |
| --- | --- | --- | --- | --- |
| Packaged add-ons | 64 | 64 | 87 | 87 |
| Skin | Xonfluence 5.1.1 | Xonfluence 6.0.7 | Xonfluence SKINBASE 5.1 | Xonfluence 6.0.8 |
| Appearance and weather | Fire colors, Massive font, Gismeteo | Fire colors, Massive font, Gismeteo | Fire colors, Massive font, Gismeteo | Fire colors, Massive font, Gismeteo |
| IPTV playlist and guide | PC Kodi IPTV Simple profile; credentialed URLs are public | PC Kodi IPTV Simple profile; credentialed URLs are public | GIPTV 3.1.3 and IPTV Simple; USA/24/7 groups with a filtered 24-hour guide | GIPTV 3.1.3 and IPTV Simple; USA/24/7 groups with a filtered 24-hour guide |
| Menus and views | PC Movies & Shows, Anime, TV, and Sports shortcuts with bundled icons | PC Movies & Shows, Anime, TV, and Sports shortcuts with bundled icons | Xonfluence video views plus Preview List for TV channels | Xonfluence video views plus Preview List for TV channels |
| Saved add-on profiles | Otaku reset for first-run setup; other personal profiles omitted | Otaku reset for first-run setup; other personal profiles omitted | Selected October 11 profiles restored; existing Otaku profile retained | Selected October 11 profiles restored; existing Otaku profile retained |
| Screensaver | Not configured by this build | Not configured by this build | Kodi's built-in Dim | Kodi's built-in Dim |
| Automatic add-on updates | Enabled | Enabled | Enabled | Enabled |
| Device-specific native add-ons | Installed by Kodi | Installed by Kodi | Installed by Kodi | Installed by Kodi |

The public releases are built from the October 24 snapshot without machine-specific paths, caches, or Windows-native binaries. They include the PC Kodi IPTV Simple instance settings, sanitized skin and weather preferences, and Otaku's context database; the playlist and EPG URLs contain credentials and are publicly accessible. Bundled add-on API defaults are also readable in the ZIP. Kodi obtains the compatible PVR IPTV Simple add-on and other native components for each operating system. Individual third-party add-ons may still depend on services or components unavailable on a particular device.

The public video add-ons are Aliunde K19, Gratis Red, Jet Guide, Mad Titan Sports, Maneflix, Otaku, Scrubs V2, SportHD, TATV2, and WatchNixtoons2. The archives also include the Xonfluence skin, Gismeteo weather, artwork, repositories, and supporting libraries. The October 24 context.otaku database is included for Otaku 5.3.4; the Wizard clears Otaku's existing saved profile so its first-run prompts appear after installation. Kodi may later update Otaku from an enabled repository because automatic add-on updates remain enabled. The exact package list for each Kodi version is in [Build package inventory](#build-package-inventory) below.

The private video add-ons are Absolution, Dailymotion, The Gears, Genocide, GIPTV, Homelander, Jet Guide, Loop Guide, Loop TV, Mad Titan Sports, Otaku, TATV2, The Chains, WatchNixtoons2, and Zoro. Forge and C.O.S.M.O.S video add-ons are omitted, and their Xonfluence shortcuts are cleared by Wizard 1.0.86; their existing saved profiles are retained for recovery. Both archives contain the same 87 add-on IDs except for their Kodi-specific Xonfluence skins. They include Gismeteo, artwork, Otaku's repository, and supporting libraries. The saved GIPTV and IPTV Simple setup contains 9,689 channels in USA and 24/7 groups, keeps their original IDs and logos, and generates a filtered guide for those groups. The TV channel view is Preview List. Selected October 11 profiles are restored; an existing Otaku profile is retained, while a clean installation starts Otaku with its defaults. The full private package list is below.

## Recent updates

| Release | Change |
| --- | --- |
| **Private Builds 1.0.64 and 1.0.77** | Updated Absolution to 4.4.2, The Gears to 2.4.5, Genocide to 7.0.0, and The Chains to 6.0.3. Automatic add-on updates remain enabled. Public builds are unchanged. |
| **Wizard 1.0.86 / Private Builds 1.0.63 and 1.0.76** | When these private builds are applied, queues a reset of stale Forge and C.O.S.M.O.S Xonfluence shortcuts for Kodi's next start. The cleanup is limited to these two entries. Local regression and archive checks passed; live verification of this Wizard update is pending. |
| **Wizard 1.0.85 / Private Builds 1.0.62 and 1.0.75** | Removed Forge and C.O.S.M.O.S video add-ons from both private archives and retained their saved profiles for recovery. Shared dependencies, GIPTV, IPTV Simple settings, and the guide are retained. Both ZIPs passed archive integrity, dependency, and Wizard validation. Kodi 22 build 1.0.75 installed on a Fire Stick and removed both add-ons, but stale Xonfluence shortcuts reappeared after restart; Wizard 1.0.86 addresses that restart path. Kodi 21.3 Android remains untested. |
| **Wizard 1.0.84** | Added recognition of Kodi's first-time native IPTV Simple Client install prompt when Xonfluence reports an empty dialog heading. This automatic prompt handling passed mock checks but has not yet been tested on a first-time device install. |
| **Wizard 1.0.83 / Private Kodi 22 Build 1.0.74** | Removed the redundant skin lookup and repository refresh that stalled the first Fire Stick install, and corrected interrupted-install transaction recovery. The next Fire Stick install completed after one manual Kodi prompt for IPTV Simple. All 89 packaged add-ons and IPTV Simple 22.6.4 were enabled; guide titles appeared after restart. Kodi 21.3 Android remains untested. |
| **Wizard 1.0.82 / Private Builds 1.0.61 and 1.0.74** | Rebuilt both private archives from the October 11 Kodi backup with 89 portable add-ons each. Removed Windows binaries, expired guide data, Kodi databases, and caches; kept the USA/24/7 lineup, channel IDs, logos, and saved GIPTV settings. Kodi installs its own native IPTV Simple client. Fixed the out-of-range 420-minute refresh setting to 120 minutes and added Kodi 22 local-file watching when supported. Both archives passed integrity, dependency, path, and Wizard validation. The first Fire Stick install hung in Wizard; 1.0.83 addresses that install path. |
| **Wizard 1.0.81 / Private Builds 1.0.59 and 1.0.72** | GIPTV exports a complete guide before IPTV Simple starts its first import. The client and GIPTV instance are enabled at the end of installation, and native local-file refresh replaces GIPTV's disable/re-enable cycle. Both private ZIPs passed integrity and Wizard archive checks; the first-install handshake passed focused regression tests. A live install of these versions is still pending. |
| **Private Builds 1.0.58 and 1.0.71** | Repaired GIPTV's saved settings format for Kodi's version 2 loader and removed default markers that reset saved values. The Kodi 22 release was installed on a Fire Stick; its guide populated after Kodi's PVR cache was cleared manually. The next release automates guide preparation before the first scan. |
| **Wizard 1.0.80 / Private Builds 1.0.57 and 1.0.70** | Added guide preservation and a startup gate. A Fire Stick test later showed the gate could leave the GIPTV PVR instance disabled and Kodi could cache an empty initial guide. Wizard 1.0.81 corrects that sequence. |
| **Private Builds 1.0.56 and 1.0.69** | Updated Loop Guide to 3.8.4 and the paired Account Manager Lite/Account Viewer packages to 1.2.1/1.1.6. The earlier eight Kodi 21.3 and nine Kodi 22 package updates remain included. The newer C.O.S.M.O.S release was held for device testing because it adds substantially more artwork and more frequent background checks on a TV that has reported memory pressure. Both archives passed ZIP, dependency, and Wizard 1.0.79 validation; playback and long-running TV stability remain to be tested. |
| **Private Builds 1.0.55 and 1.0.68** | Updated Jet Guide, Mad Titan Sports, WatchNixtoons2, JetExtractors, ResolveURL, CocoScrapers, GearsScrapers, and Up Next from compatible repository packages. Kodi 22 also updates Skin Shortcuts. Otaku stays at 5.3.4 because that is the current version in its configured repository. Saved profiles, the GIPTV reset fix, and the platform-specific IPTV Simple install flow are unchanged. Both archives passed ZIP, dependency, and Wizard 1.0.79 checks; playback and long-running TV stability have not yet been tested with these releases. |
| **Wizard 1.0.79 / Private Builds 1.0.54 and 1.0.67** | GIPTV keeps its last working playlist and guide when a refresh fails, and a guide-only update no longer disables and restarts IPTV Simple. Portable PVR paths avoid an unnecessary settings rewrite on first startup. The Wizard validates and preserves a complete packaged guide checkpoint; an empty guide still fetches its first listings after startup. Both archives passed ZIP and GIPTV refresh regression checks. The Kodi 22 TV was inspected before release; the new builds have not yet been installed on the TV. |
| **Wizard 1.0.78 / Public Builds 1.0.36** | Rebuilt both public archives from the October 24 PC backup. Restored Otaku 5.3.4 and its required context database, reset Otaku's saved profile for first-run setup, restored Scrubs V2 artwork, and corrected Maneflix and EZ Maintenance+ fanart paths. The Wizard verifies IPTV Simple after installation and shows a clear message if enabling it fails. BlueStacks Kodi 22 installed the build with all 64 packaged add-ons and IPTV Simple enabled; playback and Kodi 21.3 were not runtime-tested. |
| **Private Builds 1.0.53 and 1.0.66** | Replaced Aerial with Kodi's built-in Dim screensaver to address black screens after waking. Kept the filtered USA/24/7 GIPTV playlist and guide, Preview List TV view, and low-memory playback and guide settings. Otaku 5.3.4 was reinstalled from Otaku's repository with saved Otaku settings reset; Hooty's repository, Xstream Pro, and OptiKlean were removed. |
| **Public Builds 1.0.34–1.0.35** | Restored the configured Xonfluence video add-on icons, improved the platform-compatible IPTV Simple install flow, and let Otaku start when optional Simkl metadata was missing. Build 1.0.36 supplies Otaku's required database. |

Updating the Wizard alone does not apply a newer full build. Reopen **Public Builds** or **Private Builds** and install the build matching your Kodi version.

Older public download parts remain available for existing Wizard installs. Update the Wizard to 1.0.86 and choose public build 1.0.36 to use the current public archives.

## Help with installation

- **A new build does not appear:** update KingBlap Wizard to 1.0.86, reopen the build list, and check Kodi's version under **Settings → System information**.
- **Forge or C.O.S.M.O.S still appears on the Movies & Shows menu after removal:** update KingBlap Wizard to 1.0.86, apply the current private build for your Kodi version, then restart Kodi. Updating the Wizard alone does not queue the shortcut reset.
- **Kodi version mismatch:** use the Kodi 21.3 build on Kodi 21.3 or the Kodi 22 build on Kodi 22.
- **A dependency cannot install:** enable Kodi's official add-on repository, check the device's connection and free storage, and retry the compatible dependency.
- **Installation stops or Kodi closes:** update to Wizard 1.0.86, which retains interrupted-install transaction recovery and handling for Kodi's first-time IPTV Simple Client prompt under Xonfluence. Reopen Kodi and the Wizard. If Kodi asks to install the native IPTV Simple Client, accept the prompt. If the build did not finish, retry after checking free space; the Wizard needs room for the download, staged add-ons, and recovery data. Automatic prompt handling still needs a live first-install test.
- **IPTV Simple is enabled but the guide is empty after a private build apply:** allow the first GIPTV guide download to complete. Kodi 22's local-file watcher can reload a finished guide when the installed IPTV Simple version supports it; Kodi 21.3 may wait up to 120 minutes for its next timed import. If the XMLTV file has current programmes but Kodi still shows only channels, use **Settings → PVR & Live TV → Guide → Clear data** once while playback is stopped; Kodi will reimport the guide. [Kodi documents this guide-cache action](https://kodi.wiki/view/Settings/Live_TV/Guide). If the file stays empty, check the Kodi log for the GIPTV sync error.
- **GIPTV still resets or Kodi exits after installing a private build:** check that the installed build is 1.0.64 for Kodi 21.3 or 1.0.77 for Kodi 22, with Wizard 1.0.86. If the problem continues, collect a fresh Kodi log and Android exit reason. Both archives passed package and Wizard checks; long-running stability still needs device observation.
- **The public IPTV guide or playlist is unavailable:** the public build uses the PC Kodi PVR URLs. They contain credentials and are shared with every ZIP download; contact the owner if they need to be changed.
- **Otaku changes version after installation:** the public ZIP installs Otaku 5.3.4, but Kodi can update it later. To keep 5.3.4, open **Add-ons → My add-ons → Video add-ons → Otaku → Information** and turn off **Auto-update** for Otaku.

## Downloads

- [Repository installer 1.0.0](https://kingblap.github.io/repository.kingblap-1.0.0.zip)
- [KingBlap Wizard 1.0.86](https://kingblap.github.io/repo/zips/plugin.program.kingblapwizard/plugin.program.kingblapwizard-1.0.86.zip)
- [Current public and private build list](https://kingblap.github.io/builds.txt)
- [Repository add-on catalog](https://kingblap.github.io/repo/zips/addons.xml)
- [Repository website and installation guide](https://kingblap.github.io/)

Public builds download through **Wizard → Public Builds**. Private builds download through **Wizard → Private Builds** after entering the private access code.

## Build package inventory

The tables list the add-on packages actually bundled in the current public and private archives. The Kodi-compatible PVR IPTV Simple client is installed by the Wizard through the device's enabled Kodi add-on repository; it is not bundled because its native component is platform-specific. Public archives include the PC playlist and guide profile, whose URLs contain credentials and are visible to anyone who downloads a public ZIP. Private archives include the separate GIPTV and IPTV Simple setup.

### Public packages

| Add-on ID | Kodi 21.3 | Kodi 22 |
| --- | ---: | ---: |
| `context.otaku` | 1.0.35 | 1.0.35 |
| `metadata.generic.albums` | 1.0.20 | 1.0.20 |
| `metadata.generic.artists` | 1.0.20 | 1.0.20 |
| `metadata.tvshows.themoviedb.org.python` | 2.0.9 | 2.0.9 |
| `plugin.program.pvr.setup` | 1.4.1 | 1.4.1 |
| `plugin.video.aliundek19` | 0.3.9 | 0.3.9 |
| `plugin.video.gratisred` | 2.0.8 | 2.0.8 |
| `plugin.video.jet_guide` | 0.0.22 | 0.0.22 |
| `plugin.video.madtitansports` | 2.0.46.1 | 2.0.46.1 |
| `plugin.video.maneflix` | 1.0.6.1 | 1.0.6.1 |
| `plugin.video.otaku` | 5.3.4 | 5.3.4 |
| `plugin.video.scrubsv2` | 5.1.42 | 5.1.42 |
| `plugin.video.sporthdme` | 0.1.91 | 0.1.91 |
| `plugin.video.tatv2` | 1.0.3 | 1.0.3 |
| `plugin.video.watchnixtoons2` | 0.14.24 | 0.14.24 |
| `repository.aliunde` | 1.9.5 | 1.9.5 |
| `repository.bugatsinho` | 2.8 | 2.8 |
| `repository.diggz` | 28 | 28 |
| `repository.jewrepo` | 1.6.0 | 1.6.0 |
| `repository.Magnetic` | 1.1.0b | 1.1.0b |
| `repository.otaku` | 1.0 | 1.0 |
| `repository.peno64` | 1.5 | 1.5 |
| `repository.redwizard` | 1.2.2 | 1.2.2 |
| `repository.thecrew` | 0.3.8 | 0.3.8 |
| `resource.images.kingblapbackgrounds` | 1.0.0 | 1.0.0 |
| `resource.images.skinbackgrounds.xonfluence` | 0.0.1 | 0.0.1 |
| `script.ezmaintenanceplus` | 2026.04.05.0 | 2026.04.05.0 |
| `script.favourites` | 8.1.2 | 8.1.2 |
| `script.gratisred.artwork` | 1.0.6 | 1.0.6 |
| `script.image.resource.select` | 3.0.2 | 3.0.2 |
| `script.module.backports.zoneinfo` | 0.2.1 | 0.2.1 |
| `script.module.beautifulsoup4` | 4.12.2 | 4.12.2 |
| `script.module.certifi` | 2023.5.7 | 2023.5.7 |
| `script.module.chardet` | 5.1.0 | 5.1.0 |
| `script.module.dateutil` | 2.8.2 | 2.8.2 |
| `script.module.defusedxml` | 0.6.0+matrix.1 | 0.6.0+matrix.1 |
| `script.module.dropbox` | 10.3.1+matrix.1 | 10.3.1+matrix.1 |
| `script.module.future` | 1.0.0+matrix.1 | 1.0.0+matrix.1 |
| `script.module.idna` | 3.10.0 | 3.10.0 |
| `script.module.inputstreamhelper` | 0.8.6 | 0.8.6 |
| `script.module.jetextractors` | 3.3.29 | 3.3.29 |
| `script.module.kodi-six` | 0.1.3.1 | 0.1.3.1 |
| `script.module.microjenscrapers` | 1.4 | 1.4 |
| `script.module.pyamf` | 0.8.10+matrix.4 | 0.8.10+matrix.4 |
| `script.module.pyjsparser` | 3.0.0 | 3.0.0 |
| `script.module.pyqrcode` | 1.2.1+matrix.4 | 1.2.1+matrix.4 |
| `script.module.pytz` | 2023.3.0+matrix.1 | 2023.3.0+matrix.1 |
| `script.module.requests` | 2.31.0 | 2.31.0 |
| `script.module.resolveurl` | 5.1.212 | 5.1.212 |
| `script.module.routing` | 0.2.3+matrix.1 | 0.2.3+matrix.1 |
| `script.module.simplejson` | 3.19.1+matrix.1 | 3.19.1+matrix.1 |
| `script.module.simpleplugin3` | 3.0.6+matrix.1 | 3.0.6+matrix.1 |
| `script.module.six` | 1.16.0+matrix.1 | 1.16.0+matrix.1 |
| `script.module.soupsieve` | 2.4.1 | 2.4.1 |
| `script.module.tabulate` | 0.9.1.2 | 0.9.1.2 |
| `script.module.tzdata` | 2023.3.0+matrix.1 | 2023.3.0+matrix.1 |
| `script.module.tzlocal` | 5.0.1 | 5.0.1 |
| `script.module.unidecode` | 1.3.6 | 1.3.6 |
| `script.module.urllib3` | 2.2.3 | 2.2.3 |
| `script.scrubsv2.artwork` | 1.6 | 1.6 |
| `script.xbmcbackup` | 1.7.3 | 1.7.3 |
| `service.xbmc.versioncheck` | 0.5.30+matrix.1 | 0.5.30+matrix.1 |
| `skin.xonfluence` | 5.1.1 | 6.0.7 |
| `weather.gismeteo` | 0.6.4+matrix.1 | 0.6.4+matrix.1 |

### Private packages

Kodi 21.3 and Kodi 22 each have 87 bundled packages. A dash means that package is not in that build. Packages can update later from enabled repositories.

| Add-on ID | Kodi 21.3 private | Kodi 22 private |
| --- | ---: | ---: |
| `context.otaku` | 1.0.35 | 1.0.35 |
| `context.seren` | 3.0.2 | 3.0.2 |
| `metadata.generic.albums` | 1.0.20 | 1.0.20 |
| `metadata.generic.artists` | 1.0.20 | 1.0.20 |
| `metadata.tvshows.themoviedb.org.python` | 2.0.9 | 2.0.9 |
| `plugin.video.absolution` | 4.4.2 | 4.4.2 |
| `plugin.video.dailymotion_com` | 2.4.5 | 2.4.5 |
| `plugin.video.gears` | 2.4.5 | 2.4.5 |
| `plugin.video.genocide` | 7.0.0 | 7.0.0 |
| `plugin.video.giptv` | 3.1.3 | 3.1.3 |
| `plugin.video.homelander` | 1.3.1 | 1.3.1 |
| `plugin.video.jet_guide` | 0.0.21 | 0.0.21 |
| `plugin.video.loopguide` | 3.8.2 | 3.8.2 |
| `plugin.video.looptv` | 26+matrix.2 | 26+matrix.2 |
| `plugin.video.madtitansports` | 2.0.45 | 2.0.45 |
| `plugin.video.otaku` | 5.3.4 | 5.3.4 |
| `plugin.video.tatv2` | 1.0.3 | 1.0.3 |
| `plugin.video.thechains` | 6.0.3 | 6.0.3 |
| `plugin.video.watchnixtoons2` | 0.14.23 | 0.14.23 |
| `plugin.video.zoro` | 1.1.9 | 1.1.9 |
| `program.easyplayerswitch` | 1.1.0 | 1.1.0 |
| `repository.709` | 1.0.2 | 1.0.2 |
| `repository.aliunde` | 1.9.5 | 1.9.5 |
| `repository.chainsrepo` | 0.0.15 | 0.0.15 |
| `repository.enigmawiz` | 2.1.6 | 2.1.6 |
| `repository.forge` | 0.1.0 | 0.1.0 |
| `repository.G00380316` | 3.1.1 | 3.1.1 |
| `repository.gaia.full` | 8.0.0 | 8.0.0 |
| `repository.loop` | 3.0.4 | 3.0.4 |
| `repository.Magnetic` | 1.1.0b | 1.1.0b |
| `repository.otaku` | 1.0 | 1.0 |
| `repository.peno64` | 1.5 | 1.5 |
| `repository.thecrew` | 0.3.8 | 0.3.8 |
| `resource.images.recordlabels.white` | 0.0.7 | 0.0.7 |
| `resource.images.studios.white` | 0.0.34 | 0.0.34 |
| `resource.uisounds.appletv` | 0.0.2 | 0.0.2 |
| `script.absolution.artwork` | 4.1.7 | 4.1.7 |
| `script.ezmaintenanceplus` | 2026.04.05.0 | 2026.04.05.0 |
| `script.favourites` | 8.1.2 | 8.1.2 |
| `script.homelander.artwork` | 1.0.4 | 1.0.4 |
| `script.image.resource.select` | 3.0.2 | 3.0.2 |
| `script.module.absolutionscrapers` | 4.0.5 | 4.0.5 |
| `script.module.acctmgr` | 1.2.0a | 1.2.0a |
| `script.module.acctvwr` | 1.1.5 | 1.1.5 |
| `script.module.backports.zoneinfo` | 0.2.1 | 0.2.1 |
| `script.module.beautifulsoup4` | 4.12.2 | 4.12.2 |
| `script.module.certifi` | 2023.5.7 | 2023.5.7 |
| `script.module.chainscrapers` | 1.0.8 | 1.0.8 |
| `script.module.chardet` | 5.1.0 | 5.1.0 |
| `script.module.cocoscrapers` | 1.0.39 | 1.0.39 |
| `script.module.dateutil` | 2.8.2 | 2.8.2 |
| `script.module.defusedxml` | 0.6.0+matrix.1 | 0.6.0+matrix.1 |
| `script.module.dropbox` | 10.3.1+matrix.1 | 10.3.1+matrix.1 |
| `script.module.fenomscrapers` | 1.5.4 | 1.5.4 |
| `script.module.future` | 1.0.0+matrix.1 | 1.0.0+matrix.1 |
| `script.module.gearsscrapers` | 1.6.2 | 1.6.2 |
| `script.module.homelanderscrapers` | 2.0.4 | 2.0.4 |
| `script.module.idna` | 3.10.0 | 3.10.0 |
| `script.module.inputstreamhelper` | 0.8.6 | 0.8.6 |
| `script.module.jetextractors` | 3.3.27 | 3.3.27 |
| `script.module.kodi-six` | 0.1.3.1 | 0.1.3.1 |
| `script.module.microjenscrapers` | 1.4 | 1.4 |
| `script.module.myaccounts` | 1.1.3 | 1.1.3 |
| `script.module.myconnpy` | 8.0.33 | 8.0.33 |
| `script.module.pyamf` | 0.8.10+matrix.4 | 0.8.10+matrix.4 |
| `script.module.pyjsparser` | 3.0.0 | 3.0.0 |
| `script.module.pyqrcode` | 1.2.1+matrix.4 | 1.2.1+matrix.4 |
| `script.module.pytz` | 2023.3.0+matrix.1 | 2023.3.0+matrix.1 |
| `script.module.qrcode` | 6.1.0+matrix.3 | 6.1.0+matrix.3 |
| `script.module.requests` | 2.31.0 | 2.31.0 |
| `script.module.resolveurl` | 5.1.211 | 5.1.211 |
| `script.module.routing` | 0.2.3+matrix.1 | 0.2.3+matrix.1 |
| `script.module.simplejson` | 3.19.1+matrix.1 | 3.19.1+matrix.1 |
| `script.module.simpleplugin3` | 3.0.6+matrix.1 | 3.0.6+matrix.1 |
| `script.module.six` | 1.16.0+matrix.1 | 1.16.0+matrix.1 |
| `script.module.soupsieve` | 2.4.1 | 2.4.1 |
| `script.module.tabulate` | 0.9.1.2 | 0.9.1.2 |
| `script.module.tzdata` | 2023.3.0+matrix.1 | 2023.3.0+matrix.1 |
| `script.module.tzlocal` | 5.0.1 | 5.0.1 |
| `script.module.unidecode` | 1.3.6 | 1.3.6 |
| `script.module.urllib3` | 2.2.3 | 2.2.3 |
| `script.skinshortcuts` | 3.0.4 | 3.0.4 |
| `script.xbmcbackup` | 1.7.3 | 1.7.3 |
| `service.upnext` | 1.1.9+matrix.1 | 1.1.9+matrix.1 |
| `service.xbmc.versioncheck` | 0.5.30+matrix.1 | 0.5.30+matrix.1 |
| `skin.xonfluence` | — | 6.0.8 |
| `skin.xonfluence.skinbase` | 5.1 | — |
| `weather.gismeteo` | 0.6.4+matrix.1 | 0.6.4+matrix.1 |

## Maintaining this repository

Add or replace an add-on ZIP under repo/zips/<addon-id>/<addon-id>-<version>.zip, then run python build_repository.py from the repository root. Commit the package, repo/zips/addons.xml, and repo/zips/addons.xml.md5 together.

After changing this README, run python tools/render_readme_site.py to update the website. Keep the build list and package inventory aligned with the released archives.

Individual add-ons retain their upstream metadata and licenses. The [repository catalog](https://kingblap.github.io/repo/zips/addons.xml) also contains packages that can be installed separately from the builds.
