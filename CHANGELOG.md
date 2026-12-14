# Changelog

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
