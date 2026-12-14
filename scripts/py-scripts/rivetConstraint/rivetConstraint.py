#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# © 2022 AnD CGI This work is licensed under a Creative Commons
# Attribution-ShareAlike 4.0 International License.
"""
Rivet Constraint. Creates a locator that sticks to a polygon or NURBS surface & follows it, even when it deforms.
Select two edges on a polygon object, or one point on a NURBS surface, then run rivet().

Python port of the Rivet (button) 1.0 MEL script by Michael Bazhutkin, studio Klassika, 2001.
"""

import re

import maya.cmds as cmds  # Importing The Main Maya Python Module
import maya.mel as mel  # Importing The Mel Python Wrapper Module


def rivet():
    """
    This function creates the rivet locator from the selected two mesh edges or one NURBS surface point.

    :return: Name of the rivet locator
    """
    edgeList = cmds.filterExpand(sm=32)  # Polygon Edges

    if edgeList is not None:
        if len(edgeList) != 2:
            cmds.error("Please Select Two Edges")
            return ""

        # Gets The Object & The Two Edge Numbers i.e. pCube1.e[4]
        parts = edgeList[0].split(".")
        nameObject = parts[0]
        edgeOne = float(re.findall(r"\d+", parts[1])[0])
        parts = edgeList[1].split(".")
        edgeTwo = float(re.findall(r"\d+", parts[1])[0])

        # Turns Both Edges Into Curves (createNode Selects The New Node, So ".attr" Sets It)
        nameCFMEOne = str(cmds.createNode('curveFromMeshEdge', n="rivetCurveFromMeshEdge1"))
        cmds.setAttr(".ihi", 1)
        cmds.setAttr(".ei[0]", edgeOne)
        nameCFMETwo = str(cmds.createNode('curveFromMeshEdge', n="rivetCurveFromMeshEdge2"))
        cmds.setAttr(".ihi", 1)
        cmds.setAttr(".ei[0]", edgeTwo)

        # Lofts A Surface Between The Two Curves
        nameLoft = str(cmds.createNode('loft', n="rivetLoft1"))
        cmds.setAttr(".ic", s=2)
        cmds.setAttr(".u", True)
        cmds.setAttr(".rsn", True)

        # Reads The Middle Of The Lofted Surface
        namePOSI = str(cmds.createNode('pointOnSurfaceInfo', n="rivetPointOnSurfaceInfo1"))
        cmds.setAttr(".turnOnPercentage", 1)
        cmds.setAttr(".parameterU", 0.5)
        cmds.setAttr(".parameterV", 0.5)
        cmds.connectAttr((nameLoft + ".os"), (namePOSI + ".is"), f=1)
        cmds.connectAttr((nameCFMEOne + ".oc"), (nameLoft + ".ic[0]"))
        cmds.connectAttr((nameCFMETwo + ".oc"), (nameLoft + ".ic[1]"))
        cmds.connectAttr((nameObject + ".w"), (nameCFMEOne + ".im"))
        cmds.connectAttr((nameObject + ".w"), (nameCFMETwo + ".im"))

    else:
        edgeList = cmds.filterExpand(sm=41)  # NURBS Surface Points
        if edgeList is None:
            cmds.error("No Edges or Point Selected")
            return ""
        if len(edgeList) != 1:
            cmds.error("No One Point Selected")
            return ""

        # Gets The Object & The UV Of The Point i.e. nurbsPlane1.uv[0.5][0.5]
        parts = edgeList[0].split(".")
        nameObject = parts[0]
        uvValues = re.findall(r"\[(.*?)\]", edgeList[0])
        if len(uvValues) != 2:
            cmds.error("Could not read selected surface point UV values")
            return ""
        u = float(uvValues[0])
        v = float(uvValues[1])

        # Reads The Selected Point On The Surface
        namePOSI = str(cmds.createNode('pointOnSurfaceInfo', n="rivetPointOnSurfaceInfo1"))
        cmds.setAttr(".turnOnPercentage", 0)
        cmds.setAttr(".parameterU", u)
        cmds.setAttr(".parameterV", v)
        cmds.connectAttr((nameObject + ".ws"), (namePOSI + ".is"), f=1)

    # Creates The Locator With An Aim Constraint For Its Rotation
    nameLocator = str(cmds.createNode('transform', n="rivetOrient_1"))
    cmds.createNode('locator', p=nameLocator, n=(nameLocator + "Shape"))
    nameAC = str(cmds.createNode('aimConstraint', p=nameLocator, n=(nameLocator + "_rivetAimConstraint_1")))
    cmds.setAttr(".tg[0].tw", 1)
    cmds.setAttr(".a", 0, 1, 0, type="double3")
    cmds.setAttr(".u", 0, 0, 1, type="double3")

    # Hides The Constraint Channels
    for attr in ['v', 'tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz']:
        cmds.setAttr("." + attr, k=False)

    # Green Outliner & Viewport Color
    cmds.setAttr((nameLocator + ".useOutlinerColor"), 1)
    cmds.setAttr((nameLocator + ".outlinerColor"), 0, 1, 0)
    cmds.setAttr((nameLocator + ".overrideEnabled"), 1)
    cmds.setAttr((nameLocator + ".overrideColor"), 13)

    # Position From The Surface, Rotation From The Surface Normal & Tangent
    cmds.connectAttr((namePOSI + ".position"), (nameLocator + ".translate"))
    cmds.connectAttr((namePOSI + ".n"), (nameAC + ".tg[0].tt"))
    cmds.connectAttr((namePOSI + ".tv"), (nameAC + ".wu"))
    cmds.connectAttr((nameAC + ".crx"), (nameLocator + ".rx"))
    cmds.connectAttr((nameAC + ".cry"), (nameLocator + ".ry"))
    cmds.connectAttr((nameAC + ".crz"), (nameLocator + ".rz"))

    # Selects The Rivet & Refreshes The Outliner & Attribute Editor
    cmds.select(nameLocator, r=1)
    if not cmds.about(batch=True):
        mel.eval('AEdagNodeCommonRefreshOutliners()')
        mel.eval('AttributeEditor;updateAE("{}")'.format(nameLocator))
    return nameLocator
