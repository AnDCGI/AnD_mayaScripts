#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# © 2020 AnD CGI This work is licensed under a Creative Commons
# Attribution-ShareAlike 4.0 International License.
"""
Maya Save Scene. Saves the open scene as a new Maya ASCII version i.e. shot010_v003.ma, the next free version
number is picked automatically. Originally made for a cache pipeline, where the camera name holds the scene name.

Optional settings in ~/Documents/AnD_mayaScripts/config.json:
    save_scene_root   : Folder where the versions are saved, defaults to the project's scenes folder
    save_scene_prefix : Name of the versions, defaults to the scene or camera name
"""

import re
from pathlib import Path

import maya.cmds as cmds  # Importing The Main Maya Python Module

from AnD_mayaCommon import ensureDirectory, getConfigValue

VERSION_PATTERN = re.compile(r"_v(\d{3})\.ma$", re.IGNORECASE)


# Keeps Only Letters, Numbers & Underscores In A Name
def getSafeName(value):
    value = re.sub(r"[^A-Za-z0-9_]+", "_", value.strip())
    return value.strip("_") or "maya_scene"


def getDefaultName():
    """
    This function gets the name for the versions, from the scene name, else the first non default camera.

    :return: Safe scene name
    """
    sceneName = cmds.file(query=True, sceneName=True)
    if sceneName:
        # Drops The Old Version i.e. shot010_v002 Gives shot010, So The Next Save Is shot010_v003
        return getSafeName(re.sub(r"_v\d{3}$", "", Path(sceneName).stem, flags=re.IGNORECASE))

    cameras = [cam for cam in (cmds.listCameras(perspective=True) or []) if cam != "persp"]
    if cameras:
        return getSafeName(cameras[0])

    return "maya_scene"


def getNextVersionPath(directory, prefix):
    """
    This function finds the next free version number in the folder.

    :param directory: Gets the save folder
    :param prefix: Gets the scene name
    :return: Path of the next version i.e. shot010_v004.ma
    """
    versions = []
    for path in directory.glob("{}_v*.ma".format(prefix)):
        match = VERSION_PATTERN.search(path.name)
        if match:
            versions.append(int(match.group(1)))
    version = max(versions, default=0) + 1
    return directory / "{}_v{:03d}.ma".format(prefix, version)


def saveVersionedScene():
    """
    This function saves the open scene as the next version.

    :return: Path of the saved file
    """
    workspaceRoot = cmds.workspace(query=True, rootDirectory=True)
    defaultRoot = Path(workspaceRoot) / "scenes" if workspaceRoot else Path.home() / "maya" / "scenes"
    saveRoot = ensureDirectory(getConfigValue("save_scene_root", str(defaultRoot)))
    prefix = getSafeName(getConfigValue("save_scene_prefix", getDefaultName()))
    targetPath = getNextVersionPath(saveRoot, prefix)

    cmds.file(rename=str(targetPath))
    cmds.file(save=True, type="mayaAscii")
    cmds.inViewMessage(amg="Saved scene as <hl>{}</hl>".format(targetPath.name), pos="midCenter",
                       font="Cascadia Mono SemiBold", fade=True)
    return targetPath


# Saves When Run As A Script, Importing It Only Loads The Functions
if __name__ == '__main__':
    saveVersionedScene()
