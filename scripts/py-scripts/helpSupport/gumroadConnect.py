#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# © 2026 AnD CGI This work is licensed under a Creative Commons
# Attribution-ShareAlike 4.0 International License.
"""
Gumroad Connect. Opens the AnD CGI support page on Gumroad in the default browser.
"""

import maya.cmds as cmds  # Importing The Main Maya Python Module


def showHelp():
    cmds.showHelp("https://andlabs.gumroad.com/coffee", absolute=True)
