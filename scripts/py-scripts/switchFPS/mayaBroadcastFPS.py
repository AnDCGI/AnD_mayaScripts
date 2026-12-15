#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# © 2020 AnD CGI This work is licensed under a Creative Commons
# Attribution-ShareAlike 4.0 International License.
"""
Maya Broadcast FPS. This script is designed to work as a shelf button inside maya which will open a pop-up window with 
all the presets. The tool changes the FPS based on selected preset, although kind of a similar option is available 
inside Maya the problem is timeline and time slider goes into float values, this fixes that also sets the Start & End 
as user defined values respectively.

Disclaimer! This doesn't change any keyframe nor convert FPS, it just sets FPS, meant to be used on an empty scene
"""

import maya.cmds as cmds  # Importing The Main Maya Python Module
import maya.mel as mel  # Importing The Mel Python Wrapper Module

VERSION = 1.0
WINDOW_ID = 'SetDesiredFPS'  # Declaring Window ID
UI_WIDTH = 260
LABEL_WIDTH = 90
FPS_LIST = [' ', 'Game 15 FPS', 'Film 24 FPS', 'PAL/SECAM 25 FPS', 'NTSC 30 FPS', 'Show 48 FPS', 'PAL F 50 FPS',
            'NTSC F 60 FPS']

def SetButtonPush(*args):
    """
    This function sets the frames per second (FPS) based on the selected option in the option menu.
    It also starts the playback and displays a message in the viewport to indicate the FPS change.
    """
    # Get Selected FPS Value From Option Menu
    currentValue = cmds.optionMenu('Select_FPS', query=True, value=True)
    # Get Start & End Frame Values From the Int Fields
    cMinTime = cmds.intField('strtFrame', query=True, value=True)
    cMaxTime = cmds.intField('endFrame', query=True, value=True)

    # Set FPS & Start, End Frame Based on Selected Value
    if currentValue == 'Game 15 FPS':
        setFPS(cMinTime, cMaxTime, 'game', 15)
    elif currentValue == 'Film 24 FPS':
        setFPS(cMinTime, cMaxTime, 'film', 24)
    elif currentValue == 'PAL/SECAM 25 FPS':
        setFPS(cMinTime, cMaxTime, 'pal', 25)
    elif currentValue == 'NTSC 30 FPS':
        setFPS(cMinTime, cMaxTime, 'ntsc', 30)
    elif currentValue == 'Show 48 FPS':
        setFPS(cMinTime, cMaxTime, 'show', 48)
    elif currentValue == 'PAL F 50 FPS':
        setFPS(cMinTime, cMaxTime, 'palf', 50)
    elif currentValue == 'NTSC F 60 FPS':
        setFPS(cMinTime, cMaxTime, 'ntscf', 60)


def setFPS(cMinTime, cMaxTime, unit, fps):
    """
    This function sets the FPS, starts the playback and displays a message in the viewport

    :param cMinTime: Gets the Start Frame Number
    :param cMaxTime: Gets the End Frame Number
    :param unit: Gets the Unit i.e. game, film etc
    :param fps: Gets the fps for that unit
    """
    mel.eval(f'currentUnit -time {unit}')
    mel.eval('playbackOptions -ps 0')
    mel.eval(f'playbackOptions -e -ast {cMinTime}-min {cMinTime}-max {cMaxTime}-aet {cMaxTime}')
    mel.eval('playButtonStart')
    cmds.inViewMessage(amg=f'Changed FPS to <hl>{fps}</hl>', pos='midCenter', font="Cascadia Mono SemiBold", fade=True)


def createLabelRow(label):
    """
    This function starts a row with a label on the left, the control made next fills the rest of the row.

    :param label: Gets the label text
    """
    cmds.rowLayout(numberOfColumns=2, columnWidth2=(LABEL_WIDTH, UI_WIDTH - LABEL_WIDTH),
                   columnAttach=[(1, 'left', 10), (2, 'both', 10)])
    cmds.text(label=label)


# Defines Close Button Action
def CloseButtonPush(*args):
    if cmds.window(WINDOW_ID, exists=True):
        cmds.deleteUI(WINDOW_ID, window=True)


def mayaBroadcastFPSUI():
    """
    This function creates the FPS Switch window, the frame fields start with the current animation range.
    """
    CloseButtonPush()  # Check To See If Window Exists

    # Maya Remembers The Old Window Size, So It's Removed
    if cmds.windowPref(WINDOW_ID, exists=True):
        cmds.windowPref(WINDOW_ID, remove=True)

    cAnimationStartTime = cmds.playbackOptions(q=True, ast=True)  # Gets The Start
    cAnimationEndTime = cmds.playbackOptions(q=True, aet=True)  # Gets The End

    # Creates Actual Window
    window = cmds.window(WINDOW_ID, title='Maya FPS Switch', resizeToFitChildren=True, sizeable=False, tlb=True)

    # Creates Layout
    cmds.frameLayout(label='Broadcast FPS Options', collapsable=False, mw=5, mh=5)
    cmds.columnLayout(width=UI_WIDTH, columnWidth=UI_WIDTH, columnAlign='center', rowSpacing=4)
    cmds.text(label='AnD CGI CC BY-SA 4.0', font='smallPlainLabelFont', width=UI_WIDTH, align='center')
    cmds.separator(h=5, width=UI_WIDTH, style='in')

    # FPS Menu, The Empty First Item Makes Sure A Rate Is Picked
    createLabelRow('Select FPS')
    cmds.optionMenu('Select_FPS', width=UI_WIDTH - LABEL_WIDTH - 20)
    for item in FPS_LIST:
        cmds.menuItem(label=item)
    cmds.setParent('..')

    # Creates Frame Input Fields
    createLabelRow('Start Frame')
    cmds.intField('strtFrame', value=cAnimationStartTime)
    cmds.setParent('..')
    createLabelRow('End Frame')
    cmds.intField('endFrame', value=cAnimationEndTime)
    cmds.setParent('..')
    cmds.separator(h=5, width=UI_WIDTH)

    # Creates Buttons, Two Equal Columns
    halfWidth = UI_WIDTH // 2
    cmds.rowLayout(numberOfColumns=2, columnWidth2=(halfWidth, halfWidth),
                   columnAttach2=('both', 'both'), columnOffset2=(2, 2))
    cmds.button(label='Set', command=SetButtonPush)
    cmds.button(label='Close', command=CloseButtonPush)
    cmds.setParent('..')
    cmds.setParent('..')

    # Shows Window
    cmds.showWindow(window)


# Opens The Window From The Shelf, Skipped In Batch Mode
if not cmds.about(batch=True):
    mayaBroadcastFPSUI()
