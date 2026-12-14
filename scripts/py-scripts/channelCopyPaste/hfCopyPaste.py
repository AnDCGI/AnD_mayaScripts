#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# © 2022 AnD CGI This work is licensed under a Creative Commons
# Attribution-ShareAlike 4.0 International License.
"""
Channel Copy Paste. Copies the highlighted channel box values of the first selected object & pastes them on every
selected object. The values are stored in a file inside the system temp folder, so it works between separate Maya
sessions as well.

Script originally taken from Toadstorm Nerdblog, modified to work on Python 3.

To copy, highlight the channels in the channel box & run:
    import hfCopyPaste as hfCP
    hfCP.copyChan()

To paste, select the objects & run:
    hfCP.pasteChan()
"""

import json

import maya.cmds as cmds  # Importing The Main Maya Python Module

from AnD_mayaCommon import getTempStateFile

CLIPBOARD_PATH = getTempStateFile("and_maya_channel_clipboard.json")


# Gets The Highlighted Channels From The Channel Box
def getSelectedChannels():
    xformChannels = cmds.channelBox("mainChannelBox", query=True, sma=True) or []
    shapeChannels = cmds.channelBox("mainChannelBox", query=True, ssa=True) or []
    shapeObjects = cmds.channelBox("mainChannelBox", query=True, sol=True) or []
    return xformChannels, shapeChannels, shapeObjects


def copyChan():
    """
    This function copies the highlighted channel box values from the first selected object.
    """
    selection = cmds.ls(selection=True) or []
    if not selection:
        cmds.error("Select an object before copying channels.")
        return

    obj = selection[0]
    xformChannels, shapeChannels, shapeObjects = getSelectedChannels()
    # Stops Here, So The Last Copied Values Aren't Replaced With Nothing
    if not xformChannels and not shapeChannels:
        cmds.error("Highlight the channels to copy in the channel box first.")
        return
    xformValues = {}
    shapeValues = {}

    # Transform Channels i.e. tx, ry, sz
    for attr in xformChannels:
        xformValues[attr] = cmds.getAttr("{}.{}".format(obj, attr))

    # Shape Channels Are Read From The First Shape Shown In The Channel Box
    if shapeChannels and shapeObjects:
        sourceShape = shapeObjects[0]
        for attr in shapeChannels:
            shapeValues[attr] = cmds.getAttr("{}.{}".format(sourceShape, attr))

    with CLIPBOARD_PATH.open("w", encoding="utf-8") as handle:
        json.dump([xformValues, shapeValues], handle)

    cmds.inViewMessage(amg="Selected channels copied", pos="botCenter", font="Cascadia Mono SemiBold", fade=True)


def pasteChan():
    """
    This function pastes the copied channel values on every selected object & their shapes.
    Channels the object doesn't have are skipped.
    """
    objects = cmds.ls(selection=True) or []
    if not objects:
        cmds.error("Select one or more objects before pasting channels.")
        return

    if not CLIPBOARD_PATH.exists():
        cmds.error("No copied channel data found. Run copy first.")
        return

    with CLIPBOARD_PATH.open("r", encoding="utf-8") as handle:
        xformValues, shapeValues = json.load(handle)

    # Pastes Transform Channels
    for attr, value in xformValues.items():
        for obj in objects:
            try:
                cmds.setAttr("{}.{}".format(obj, attr), value)
            except RuntimeError:
                pass

    # Pastes Shape Channels On The Objects & Their Shapes
    allShapes = list(objects)
    for obj in objects:
        allShapes.extend(cmds.listRelatives(obj, shapes=True) or [])

    for attr, value in shapeValues.items():
        for shape in allShapes:
            try:
                cmds.setAttr("{}.{}".format(shape, attr), value)
            except RuntimeError:
                pass

    cmds.inViewMessage(amg="Channels pasted to <hl>{}</hl> object(s)".format(len(objects)), pos="botCenter",
                       font="Cascadia Mono SemiBold", fade=True)
