#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# © 2020 AnD CGI This work is licensed under a Creative Commons
# Attribution-ShareAlike 4.0 International License.
"""
The Batch Render Script. Designed to work as a shelf button inside Maya, the purpose is to work on as many shots as
possible in a shift. After one shot is done, click on the shelf button, it adds the scene to an auto generated batch
file, so at the end of the shift the artist can run the batch file & all added shots render one after another.

Make sure the render settings, including the render camera, are set & the scene is saved before adding it.

Optional settings in ~/Documents/AnD_mayaScripts/config.json:
    batch_render_output_dir : Folder where the .bat files are written
    batch_render_frames_dir : Render output folder passed to Render.exe -rd, defaults to a render folder next to the scene
    render_executable       : Full path of Render.exe, defaults to Render on PATH
"""

import getpass
from pathlib import Path

import maya.cmds as cmds  # Importing The Main Maya Python Module

from AnD_mayaCommon import ensureDirectory, getConfigValue, getUserFolder


# Wraps A Path In Quotes With Windows Slashes For The Batch File
def getQuoted(path):
    return '"{}"'.format(str(path).replace("/", "\\"))


def getBatchFilePath():
    """
    This function gets today's batch file i.e. 15-12-2026_DT.bat, the user's initials keep artists apart.

    :return: Path of the batch file
    """
    outputDir = getConfigValue("batch_render_output_dir", str(getUserFolder() / "batch_render"))
    outputDir = ensureDirectory(outputDir)
    user = getpass.getuser().upper()
    userTag = (user[0:1] + user[-1:]) if user else "AN"
    fileName = "{}_{}.bat".format(cmds.date(format="DD-MM-YYYY"), userTag)
    return outputDir / fileName


def getRenderOutputDir(scenePath):
    configured = getConfigValue("batch_render_frames_dir")
    if configured:
        return getQuoted(configured)
    return getQuoted(scenePath.parent / "render")


def addSceneToBatch():
    """
    This function adds a render command for the open scene to today's batch file.

    :return: Path of the batch file
    """
    sceneName = cmds.file(query=True, sceneName=True)
    if not sceneName:
        cmds.error("Save the current scene before adding it to a batch render.")
        return

    scenePath = Path(sceneName)
    renderExecutable = getConfigValue("render_executable", "Render")
    command = "{} -r file -rd {} {}".format(getQuoted(renderExecutable), getRenderOutputDir(scenePath),
                                           getQuoted(scenePath))

    batchPath = getBatchFilePath()
    with batchPath.open("a", encoding="utf-8") as handle:
        handle.write(command + "\n")

    cmds.inViewMessage(amg="Added scene to batch render script", pos="midCenter", font="Cascadia Mono SemiBold",
                       fade=True)
    print("Batch render command appended to {}".format(batchPath))
    return batchPath
