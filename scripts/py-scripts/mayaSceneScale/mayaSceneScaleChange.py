#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# © 2020 AnD CGI This work is licensed under a Creative Commons
# Attribution-ShareAlike 4.0 International License.
"""
Maya One Click Scene Scale Change. This script is designed to change scene scale like for FX, Lighting etc. Designed to
work as a shelf button inside Maya & especially made to work with Alembic files. Every top level object goes under a
sceneScale locator, its Global Scale attribute scales the whole scene, starting at 0.1.

Disclaimer! Be careful while using it with rigged files
"""

import maya.cmds as cmds  # Importing The Main Maya Python Module
import maya.mel as mel  # Importing The Mel Python Wrapper Module


def scaleScene():
    """
    This function puts every top level object under a single sceneScale locator with a Global Scale attribute.

    :return: Name of the locator
    """
    # Turns Inherit Transform Back On For Alembic Parents, Else They Won't Follow The Scale
    cmds.select(all=True, hierarchy=True)
    selection = cmds.ls(type='AlembicNode')
    transformNode = cmds.listRelatives(selection, parent=True) if selection else []

    if transformNode:
        for obj in transformNode:
            cmds.setAttr(obj + ".inheritsTransform", 1)
    cmds.select(clear=True)

    # Collects Top Level Objects So The Locator Only Wraps The Scene Once
    cmds.select(all=True, noExpand=True)
    selection = cmds.ls(selection=True, assemblies=True)
    if not selection:
        cmds.select(clear=True)
        cmds.error("No scene assemblies found to scale.")
        return

    # Creates The Locator With A Global Scale Attribute
    locator = cmds.spaceLocator(name='sceneScale')[0]
    cmds.parent(selection, locator)
    cmds.select(locator)
    cmds.addAttr(shortName='gs', longName='globalScale', defaultValue=0.1, minValue=0.01, maxValue=100, keyable=True)

    # Connects Global Scale To The Locator's Scale Channels
    cmds.connectAttr(locator + '.gs', locator + '.scaleX')
    cmds.connectAttr(locator + '.gs', locator + '.scaleY')
    cmds.connectAttr(locator + '.gs', locator + '.scaleZ')

    # Green Outliner & Viewport Color
    cmds.setAttr(locator + ".useOutlinerColor", 1)
    cmds.setAttr(locator + ".outlinerColor", 0, 1, 0)
    cmds.setAttr(locator + ".overrideEnabled", 1)
    cmds.setAttr(locator + ".overrideColor", 13)

    # Locks & Hides Every Channel Except Visibility & Global Scale
    selected = cmds.ls(selection=True)
    for eachTrn in selected:
        for tranAttrs in cmds.listAttr(eachTrn, keyable=True) or []:
            if tranAttrs not in ('visibility', 'globalScale'):
                cmds.setAttr(eachTrn + '.' + tranAttrs, keyable=False, cb=False, lock=True)

    # Locks & Hides The Local Position & Scale Of The Locator Shape
    for eachShp in selected:
        for shp in cmds.listRelatives(eachShp, shapes=True) or []:
            for shpAtrs in cmds.listAttr(shp, string='local*') or []:
                cmds.setAttr(shp + '.' + shpAtrs, keyable=False, cb=False, lock=True)

    # Refreshes The Outliner & Attribute Editor
    if not cmds.about(batch=True):
        mel.eval('AEdagNodeCommonRefreshOutliners()')
        mel.eval('AttributeEditor;updateAE("{}")'.format(locator))
    cmds.select(clear=True)

    cmds.inViewMessage(amg='New Scene Scale <hl>0.1</hl>', pos='midCenter', font="Cascadia Mono SemiBold", fade=True)
    return locator
