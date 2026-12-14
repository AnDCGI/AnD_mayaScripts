#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# © 2022 AnD CGI This work is licensed under a Creative Commons
# Attribution-ShareAlike 4.0 International License.
"""
AnD CGI Shelf Loader. Maya runs this file on start up when the scripts folder is on the Python path, i.e. through the
andCGIScripts module. It adds the tool folders & icons, then loads the AnDCGI shelf.
"""

import maya.cmds as cmds  # Importing The Main Maya Python Module
import maya.mel as mel  # Importing The Mel Python Wrapper Module

from AnD_mayaCommon import REPO_ROOT, SHELF_FILE, addIconPath, addPyScriptPaths


def load():
    """
    This function loads the AnDCGI shelf after Maya has finished starting, the old copy of the shelf is replaced.
    """
    # Shelves Only Exist In The Maya Window, Not In Batch Mode
    if cmds.about(batch=True):
        return

    addPyScriptPaths()
    addIconPath()

    if not SHELF_FILE.is_file():
        cmds.warning(
            "AnD Maya shelf was not found: {}. Set AND_MAYA_REPO_ROOT to the "
            "AnD_mayaScripts folder if Maya cannot find it.".format(SHELF_FILE)
        )
        return

    # Removes The Old Shelf Before Loading, So It's Not Added Twice
    shelfName = SHELF_FILE.stem.replace("shelf_", "")
    if cmds.shelfLayout(shelfName, exists=True):
        cmds.deleteUI(shelfName)

    mel.eval('loadNewShelf("{}")'.format(str(SHELF_FILE).replace("\\", "/")))
    print("Loaded AnDCGI shelf from {}".format(REPO_ROOT))


# Waits Until Maya Is Ready Before Loading
cmds.evalDeferred(load)
