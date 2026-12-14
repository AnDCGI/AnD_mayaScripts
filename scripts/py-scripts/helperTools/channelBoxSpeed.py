#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# © 2023 AnD CGI This work is licensed under a Creative Commons
# Attribution-ShareAlike 4.0 International License.
"""
Channel Box Speed. Adds a slider to the viewport HUD that changes how fast values change when dragging in the channel
box, from 0.000001 up to 1000000 per step. The Reset & Delete button sets it back to normal & removes the slider.
"""

import maya.cmds as cmds  # Importing The Main Maya Python Module

HUD_ID = 'HUDchboxspeed'  # Declaring HUD ID


def SliderSpeed(hud, *args):
    """
    This function changes the speed of the mainChannelBox based on the value of the hudSliderButton.

    :param hud: Gets the hudSliderButton name
    :param args: Gets 'delete' to remove the HUD after resetting
    """
    try:
        sliderValue = cmds.hudSliderButton(hud, query=True, v=True)
        newSpeed = pow(10, sliderValue)  # Slider Goes From -6 To 6, So The Speed Is 10 To That Power
        cmds.channelBox("mainChannelBox", edit=True, spd=newSpeed)
        if newSpeed < 1.0:
            newSpeed = "%.6f" % newSpeed
        else:
            newSpeed = int(newSpeed)
        cmds.hudSliderButton(hud, e=True, sl=newSpeed)
    except RuntimeError:
        print("channelBox not existed.")
    if args and args[0] == 'delete':
        cmds.headsUpDisplay(hud, rem=True)


def channelBoxSpeedUI():
    """
    This function creates the HUD slider, an old one is replaced.
    """
    if cmds.headsUpDisplay(HUD_ID, exists=True):
        cmds.headsUpDisplay(HUD_ID, rem=True)

    cmds.hudSliderButton(HUD_ID,
                         section=2,
                         block=5,
                         visible=True,
                         sliderLabel='Speed',
                         value=0,
                         type='int',
                         minValue=-6,
                         maxValue=6,
                         sliderLabelWidth=50,
                         valueWidth=50,
                         sliderLength=100,
                         sliderIncrement=1,
                         buttonLabel='Reset & Delete',
                         buttonWidth=100,
                         buttonShape='rectangle',
                         buttonReleaseCommand=lambda: SliderSpeed(HUD_ID, 'delete'),
                         sliderDragCommand=lambda: SliderSpeed(HUD_ID))


# Creates The HUD From The Shelf, Skipped In Batch Mode
if not cmds.about(batch=True):
    channelBoxSpeedUI()
