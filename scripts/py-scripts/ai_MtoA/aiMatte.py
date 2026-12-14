#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# © 2020 AnD CGI This work is licensed under a Creative Commons
# Attribution-ShareAlike 4.0 International License.

import maya.cmds as cmds  # Importing The Main Maya Python Module


def setAiMatte(value=1):
    """
    This function turns Arnold Matte on for every mesh, NURBS surface & subdivision surface in the scene.

    :param value: Gets 1 to turn Matte on, 0 to turn it off
    :return: List of shapes that has been changed
    """
    # *Selecting Mesh, Nurbs Surfaces & Subdivition Surfaces Only, Not Everything
    # In The Scene.
    sel = cmds.ls(ni=1, typ=["mesh", "nurbsSurface", "subdiv"])
    for shape in sel:  # For Loop On Selection
        # Sets On Or Off Status
        cmds.setAttr(shape + ".aiMatte", value)
    return sel


# Runs Only When Executed Directly
if __name__ == '__main__':
    setAiMatte()
