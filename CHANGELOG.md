# Changelog

## Unreleased

- New Playblast tool and shelf button: a movie of the playback range next to
  the scene (WebM on Windows, H.264 where QuickTime is available), with an
  optional review HUD. Maya's own HUDs are hidden during the playblast and
  restored after. Built from two 2021 AnD CGI playblast scripts.
- Restyled every script to the original AnD CGI style: license header,
  docstring, camelCase names, Title Case comments. Fixed broken `Â©` headers,
  byte order marks, and mixed tabs.
- Restored credits that were lost: Channel Copy/Paste (Toadstorm Nerdblog) and
  Rivet (Python port of Michael Bazhutkin's `rivet.mel`).
- Renamed functions: `AnD_mayaCommon` helpers are camelCase,
  `batchRenderScript.addSceneToBatch()` and
  `mayaSceneScaleChange.scaleScene()`; the shelf buttons were updated.
- Window tools (DQSS, FPS, Fancy Separator, Reference Checker, Channel Box
  Speed) build their window in a function and skip it in batch mode.
  `mayaSaveScene` and `aiMatte` only run when executed directly.
- Fixed: Save Scene named the second save `_v001_v001` instead of `_v002`.
- Fixed: clicking a Fancy Separator ran a MEL procedure that doesn't exist; it
  now reopens the separator window.
- Fixed: the Reference Checker wrote `error.log` into Maya's working folder,
  crashed when a folder dialog was cancelled, and could write both PASS and
  FAIL for one file.
- Fixed: Render-Time Catmull-Clark failed on meshes in a name space.
- Removed the old `cleanUnwantedData.py` window (replaced by Super Clean),
  the unused `scripts/__init__.py` and `scripts/mel-scripts` placeholder, and
  the personal credit line in the Reference Checker. `userSetup.py` now carries
  the repo's CC BY-SA header instead of an MIT line.
- Channel Copy now stops with a message when no channel is highlighted, instead
  of clearing the clipboard. The clipboard file is JSON instead of pickle.

## v1.1.0 - 2026-12-15

- Added Super Clean (`mayaFileSanitize/superClean.py`), the 2021 Super Clean
  File tool that never reached the repo, with its window now wired to the
  clean up. It calls the helper scripts from their own folders.
- Restored `cleanNameSpace.py` and `cleanUnknwonPlugins.py`.
- Wrapped `cleanNameSpace`, `cleanUnknwonPlugins`, `aiDeleteAOV`, and
  `aiDisableAOV` in functions so Super Clean can call them; each still runs
  when executed on its own. Referenced name spaces, unknown nodes, and AOVs are
  skipped with a warning instead of stopping the script, and nested references
  are imported.
- Added a drag & drop installer (`install.mel` and `scripts/AnD_mayaInstall.py`).
  It writes `Documents/maya/modules/andCGIScripts.mod` for the folder it's
  dropped from, loads the shelf right away, and warns about other
  `andCGIScripts.mod` copies that could load an old path.
- Fixed `andCGIScripts.mod`, which had hardcoded paths from one machine and a
  wrong shelf path. It now uses paths relative to the repository.
- Replaced the Clean Unknown Plugins (CUP) shelf button with Super Clean, which
  includes that cleanup. The script still runs on its own from
  `cleanUnknwonPlugins.cleanUnknownPlugins()`.

## v1.0.1 - Final archival release (2026-04-29)

- Refreshed the project for Maya 2027/Python 3 era usage.
- Replaced deprecated shelf `imp.reload` commands with `importlib.reload`.
- Fixed the startup shelf loader so it loads the actual shelf file and exposes
  nested tool folders/icons to Maya.
- Added shared path and configuration helpers.
- Removed hardcoded production defaults from batch render and versioned save
  tools.
- Fixed Python 3 channel copy/paste behavior and moved clipboard state to the
  system temp directory.
- Cleaned up several small runtime issues in reference checking, rivet creation,
  scene scaling, fancy separators, unknown plugin cleanup, and render-time
  Catmull-Clark restore behavior.
- Added final-maintenance documentation, a tool index, and sample configuration.
