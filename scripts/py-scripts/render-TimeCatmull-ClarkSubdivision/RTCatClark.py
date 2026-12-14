#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# © 2020 AnD CGI This work is licensed under a Creative Commons
# Attribution-ShareAlike 4.0 International License.
"""
A render-time Catmull-Clark subdivision script for Maya. Tested with Maya Software, Maya Hardware, Arnold, and V-Ray.
It should work with practically any render engine inside Maya that supports the Pre & Post render scripts. This script
subdivides any mesh at render time that has smooth mesh preview 3 & reverts it back to the previous state after the
render is finished. In order for this script to work add this in Render Settings >> Common >> Render Options >>

Pre Render MEL = python("import RTCatClark;RTCatClark.preCatClark()")
Post Render MEL = python("import RTCatClark;RTCatClark.pstCatClark()")
"""

import maya.cmds as cmds  # Importing The Main Maya Python Module

PREFIX = 'pRCatClark_'  # Declaring The Name Prefix Of The Render Time Smooth Nodes


def preCatClark():
    """
    This function subdivides every polygon object in the scene that has smooth mesh preview 3 (key 3 in Maya).
    """
    objects = cmds.ls(type='mesh')

    if objects:
        for shapes in objects:
            smoothState = cmds.displaySmoothness(shapes, q=True, polygonObject=True)
            if smoothState:
                if smoothState[0] == 3:
                    cmds.displaySmoothness(shapes, polygonObject=1)
                    smoothShapes = cmds.polySmooth(shapes, ch=True, dv=2)
                    # Name Spaces & Long Paths Can't Be Used In A Node Name
                    cmds.rename(smoothShapes, PREFIX + shapes.replace(':', '_').replace('|', '_'))


def pstCatClark():
    """
    This function removes the render time subdivision & turns smooth mesh preview 3 back on.
    """
    smoothShapes = cmds.ls(type='polySmoothFace')

    if smoothShapes:
        for prim in smoothShapes:
            if prim.startswith(PREFIX):
                shapes = cmds.listConnections(prim + '.output') or []
                cmds.polySmooth(prim, e=True, dv=0)
                cmds.delete(prim)
                if shapes:
                    cmds.displaySmoothness(shapes, polygonObject=3)
                cmds.select(clear=True)
