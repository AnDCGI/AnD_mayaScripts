#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# © 2020 AnD CGI This work is licensed under a Creative Commons
# Attribution-ShareAlike 4.0 International License.

import maya.cmds as mc      # Importing The Main Maya Python Module


def disableAOV():
    """
    This function turns off every Arnold AOV in the scene, the AOV nodes are kept.

    :return: List of AOVs that has been turned off
    """
    # Getiing All AOVs In The Scene
    aovList = mc.ls(type="aiAOV") or []
    for node in aovList:
        # This Sets The Enable Disable Status
        mc.setAttr(node+".enabled", False)
        # Prints List Of AOVs That's Been Truned Off
        print("Turned Off " + node)
    return aovList


# Runs Only When Executed Directly, Super Clean Imports It As A Helper
if __name__ == '__main__':
    disableAOV()
