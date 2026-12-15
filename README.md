# Maya Scripts

This repository is a collection of Autodesk Maya shelf tools created by AnD CGI
to automate small production tasks, speed up common scene operations, and fill
workflow gaps in Maya.

## Project Status

The scripts were refreshed for Python 3 in the v1.0.1 archival release. v1.1.0
added Super Clean and a drag & drop installer. The project gets occasional
updates, not regular feature work.

Use these tools at your own risk. Some scripts were originally written for
specific studio pipelines and may need local configuration before they make
sense in another environment.

## Compatibility

- Autodesk Maya 2026 or newer (Python 3). Tested on Maya 2026.3.
- Older Maya/Python 2 releases are not supported.
- The tools use `maya.cmds` and MEL shelf commands, so they must run inside Maya.
- A few tools depend on optional renderer features, such as Arnold `aiAOV`
  nodes.

## Install

### 🔹 Drag & Drop Installation
Works on any system and with any user name.

1. Download the latest release
   (👉 [v1.1.0](https://github.com/AnDCGI/AnD_mayaScripts/releases/tag/v1.1.0))
   or clone this repository, and put the `AnD_mayaScripts` folder somewhere it
   can stay.
2. Drag `install.mel` from that folder onto the Maya viewport.

The installer writes `Documents/maya/modules/andCGIScripts.mod`, which points
at the folder, and loads the `AnDCGI` shelf right away. Every Maya version from
then on loads the shelf and tools at startup. If you move the folder later, drop
`install.mel` again.

If the installer reports other `andCGIScripts.mod` files, for example in
`C:/Program Files/Autodesk/Maya<version>/modules`, delete the ones that are old
copies. Maya may load those instead.

### 🔹 Module Path Installation
The `andCGIScripts.mod` in the repository uses relative paths. Instead of
running the installer, you can add the repository folder to Maya's module path,
for example in `Documents/maya/<version>/Maya.env`:

```text
MAYA_MODULE_PATH=C:/path/to/AnD_mayaScripts
```

### 🔹 Manual Installation
Without a module, run this in the Script Editor's Python tab. Change `repo` to
where the folder is:

```python
import os
import sys

repo = r"C:\path\to\AnD_mayaScripts"
os.environ["AND_MAYA_REPO_ROOT"] = repo
sys.path.insert(0, repo + r"\scripts")

import userSetup
userSetup.load()
```

It adds the tool folders and icons, then loads the `AnDCGI` shelf. To load it on
every Maya start, put the same lines in
`Documents/maya/<version>/scripts/userSetup.py`.

## Optional Configuration

Some legacy production scripts used hardcoded studio paths. They now read
optional settings from:

```text
~/Documents/AnD_mayaScripts/config.json
```

Use `config.sample.json` as a starting point. Environment variables with the
`AND_MAYA_` prefix also work, for example `AND_MAYA_SAVE_SCENE_ROOT`.

## Tool Index

| Tool | File | Purpose |
| --- | --- | --- |
| Arnold Delete AOV | `scripts/py-scripts/ai_MtoA/aiDeleteAOV.py` | Imports references and removes Arnold AOV nodes. |
| Arnold Disable AOV | `scripts/py-scripts/ai_MtoA/aiDisableAOV.py` | Disables all Arnold AOV nodes in the scene. |
| Arnold Matte | `scripts/py-scripts/ai_MtoA/aiMatte.py` | Enables `aiMatte` on supported shape nodes. |
| Channel Copy/Paste | `scripts/py-scripts/channelCopyPaste/hfCopyPaste.py` | Copies highlighted channel box values and pastes them onto selected objects. |
| Clean Namespace | `scripts/py-scripts/cleanNameSpace/cleanNameSpace.py` | Merges non-default namespaces back to root. |
| Clean Unknown Plugins | `scripts/py-scripts/cleanUnknwonPlugins/cleanUnknwonPlugins.py` | Removes unknown nodes, unknown plugins, and `_UNKNOWN_REF_NODE_`. |
| Super Clean | `scripts/py-scripts/mayaFileSanitize/superClean.py` | One window to clean up a scene: name spaces, unknown plugins, references, AOVs, layers, materials, lights, empty transforms, and more. Calls Clean Namespace, Clean Unknown Plugins and the Arnold AOV scripts. Destructive options ask first; a run undoes in one step. |
| Dynamics Quick Selection Set | `scripts/py-scripts/dynamicsQuickSelectionSet/dynamicsQuickSelectionSet.py` | Builds quick selection sets for FX/dynamics node types. |
| Fancy Separator | `scripts/py-scripts/fancySeparator/fancySeparator.py` | Adds colored or custom icon separators to the active Maya shelf. |
| Channel Box Speed | `scripts/py-scripts/helperTools/channelBoxSpeed.py` | Adds a HUD slider for channel box drag speed. |
| Batch Render Script | `scripts/py-scripts/mayaBatchRenderScript/batchRenderScript.py` | Appends the current scene to a daily batch render `.bat` file. |
| Playblast | `scripts/py-scripts/mayaPlayblast/mayaPlayblast.py` | Playblasts the playback range to a movie next to the scene, with an optional review HUD (scene, status & version, artist, date, camera, frame, timecode). |
| Save Scene | `scripts/py-scripts/mayaSaveScene/mayaSaveScene.py` | Saves a versioned Maya ASCII scene using configurable paths. |
| Scene Scale | `scripts/py-scripts/mayaSceneScale/mayaSceneScaleChange.py` | Parents scene assemblies under a `sceneScale` locator with a global scale attribute. |
| Reference Checker | `scripts/py-scripts/referenceFix/referenceList.py` | Scans Maya ASCII files for references outside the expected root. |
| Render-Time Catmull-Clark | `scripts/py-scripts/render-TimeCatmull-ClarkSubdivision/RTCatClark.py` | Temporarily smooths previewed meshes during render and restores them after. |
| Rivet Constraint | `scripts/py-scripts/rivetConstraint/rivetConstraint.py` | Creates a rivet locator from selected mesh edges or surface points. |
| FPS Switch | `scripts/py-scripts/switchFPS/mayaBroadcastFPS.py` | Sets Maya FPS and playback range from a small UI. |
| Support Links | `scripts/py-scripts/helpSupport/*.py` | Opens GitHub and Gumroad support links from Maya. |

## Render-Time Catmull-Clark Usage

Add these snippets in Render Settings > Common > Render Options:

```mel
Pre Render MEL = python("import RTCatClark;RTCatClark.preCatClark()")
Post Render MEL = python("import RTCatClark;RTCatClark.pstCatClark()")
```

## Known Limitations

- Some tools change the open scene directly and are intentionally
  destructive, such as Super Clean, namespace cleanup and unknown plugin
  cleanup. Save first.
- Folder and file names keep their historical typos (`cleanUnknwonPlugins`,
  `mutiple-choise.png`) so existing shelf buttons keep working.
- The Reference Checker's Find/Replace mode is not implemented yet.

## License

Except where otherwise noted, this project is licensed under the Creative
Commons Attribution-ShareAlike 4.0 International License. See `LICENSE.md`.
