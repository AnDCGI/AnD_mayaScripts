#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# © 2022 AnD CGI This work is licensed under a Creative Commons
# Attribution-ShareAlike 4.0 International License.
"""
GitHub Connect. Opens the AnD CGI GitHub page in the default browser.
"""

import maya.cmds as cmds  # Importing The Main Maya Python Module


def showHelp():
    cmds.showHelp("https://github.com/AnDCGI", absolute=True)
