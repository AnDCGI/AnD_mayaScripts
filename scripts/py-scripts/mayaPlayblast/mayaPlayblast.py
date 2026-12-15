#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# © 2026 AnD CGI This work is licensed under a Creative Commons
# Attribution-ShareAlike 4.0 International License.
"""
Maya Playblast. One click playblast of the playback range from the active viewport, saved as a movie next to the scene
file & named after it. An optional review HUD burns in the scene name, status & version, artist, date, camera, frame
counter & timecode. Maya's own HUDs are hidden while it plays & come back after, so the scene is left as it was.

Based on two AnD CGI playblast scripts from 2021.
"""

import datetime
import getpass
import os

import maya.cmds as cmds  # Importing The Main Maya Python Module
import maya.mel as mel  # Importing The Mel Python Wrapper Module

VERSION = 1.0
WINDOW_ID = 'AnDPlayblast'  # Declaring Window ID
UI_WIDTH = 340
LABEL_WIDTH = 100
SHORT_WIDTH = 120
HUD_PREFIX = 'AnDPB_'  # Every Review HUD Starts With This, So Only These Get Removed
OPTION_PREFIX = 'AnDPlayblast_'  # Saves The Window Options Between Maya Sessions

STATUS_LIST = ['Blocking', 'Spline', 'WIP', 'Final', 'Final Shot']
RESOLUTION_LIST = ['Render Settings', '1920 x 1080', '1280 x 720', '960 x 540']
DEFAULTS = {'suffix': '', 'artist': '', 'status': 'WIP', 'version': 1,
            'resolution': '1280 x 720', 'hud': 1, 'viewer': 1}


def getOption(key):
    """
    This function reads a saved window option, or its default.

    :param key: Gets the option name i.e. artist
    :return: Saved value
    """
    name = OPTION_PREFIX + key
    if cmds.optionVar(exists=name):
        return cmds.optionVar(query=name)
    return DEFAULTS[key]


def setOption(key, value):
    """
    This function saves a window option.

    :param key: Gets the option name i.e. artist
    :param value: Gets the value to save, a string or an int
    """
    name = OPTION_PREFIX + key
    if isinstance(value, str):
        cmds.optionVar(stringValue=(name, value))
    else:
        cmds.optionVar(intValue=(name, int(value)))


def getSceneInfo():
    """
    This function gets where the movie goes & what it is called. An unsaved scene goes to the project's movies folder.

    :return: Output folder & scene name
    """
    scenePath = cmds.file(query=True, sceneName=True)
    if scenePath:
        return os.path.dirname(scenePath), os.path.splitext(os.path.basename(scenePath))[0]
    movieFolder = cmds.workspace(fileRuleEntry='movie') or 'movies'
    return cmds.workspace(expandName=movieFolder), 'untitled'


def getCodecs(movieFormat):
    """
    This function lists the codecs of a playblast format, Python can't query it so it goes through MEL.

    :param movieFormat: Gets the format i.e. avi
    :return: List of codecs
    """
    return mel.eval('playblast -format "{}" -query -compression'.format(movieFormat)) or []


def getMovieFormat():
    """
    This function picks the best movie format this Maya can write. H.264 where there is QuickTime, else WebM, which
    is small & plays in any browser, else AVI.

    :return: Format & compression for cmds.playblast
    """
    formats = cmds.playblast(query=True, format=True) or []
    for movieFormat, codec in [('qt', 'H.264'), ('avfoundation', 'H.264'), ('webm', None), ('avi', None)]:
        if movieFormat in formats:
            codecs = getCodecs(movieFormat)
            if codec in codecs:
                return movieFormat, codec
            if codecs and codec is None:
                return movieFormat, codecs[0]
    return 'image', 'png'  # Image Sequence If No Movie Format Is There


def getResolution(resolution):
    """
    This function turns the resolution menu item into width & height.

    :param resolution: Gets the menu item i.e. 1280 x 720
    :return: Width & height
    """
    if resolution == 'Render Settings':
        return cmds.getAttr('defaultResolution.width'), cmds.getAttr('defaultResolution.height')
    width, height = resolution.split(' x ')
    return int(width), int(height)


def getUserName():
    """
    This function gets the computer's user name, used when the Artist field is empty.

    :return: User name or '-'
    """
    try:
        return getpass.getuser()
    except Exception:
        return '-'


def getModelPanel():
    """
    This function gets the viewport to playblast, the one in focus, else the first visible one.

    :return: Name of the model panel
    """
    panel = cmds.getPanel(withFocus=True)
    if panel and cmds.getPanel(typeOf=panel) == 'modelPanel':
        return panel
    visible = [p for p in cmds.getPanel(visiblePanels=True) or [] if cmds.getPanel(typeOf=p) == 'modelPanel']
    if not visible:
        cmds.error("No viewport is open to playblast.")
    return visible[0]


def getSound():
    """
    This function gets the sound shown on the time slider, so the movie has it too.

    :return: Name of the sound node or ''
    """
    timeSlider = mel.eval('$tmpVar = $gPlayBackSlider')
    return cmds.timeControl(timeSlider, query=True, sound=True) or ''


# Defines The Review HUD Text
def getFrameCounter():
    current = int(round(cmds.currentTime(query=True)))
    return '{} / {}'.format(current, int(cmds.playbackOptions(query=True, maxTime=True)))


def getTimecode():
    """
    This function gets the timecode of the current frame as HH:MM:SS:FF for the scene's frame rate.

    :return: Timecode string
    """
    fps = max(int(round(mel.eval('currentTimeUnitToFPS()'))), 1)
    frame = int(round(cmds.currentTime(query=True)))
    seconds, frames = divmod(frame, fps)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return '{:02d}:{:02d}:{:02d}:{:02d}'.format(hours, minutes, seconds, frames)


def addReviewHUD(sceneName, artist, statusText):
    """
    This function adds the review HUD, every HUD gets the next free block of its section.

    :param sceneName: Gets the scene name, top left
    :param artist: Gets the artist name, bottom left
    :param statusText: Gets the status & version i.e. WIP v002, top right
    """
    today = datetime.date.today().strftime('%d %b %Y')
    hudList = [('scene', 0, 'Scene', lambda: sceneName, False),
               ('status', 4, 'Status', lambda: statusText, False),
               ('artist', 5, 'Artist', lambda: artist, False),
               ('date', 5, 'Date', lambda: today, False),
               ('frame', 9, 'Frame', getFrameCounter, True),
               ('timecode', 9, 'Timecode', getTimecode, True)]
    for key, section, label, command, everyFrame in hudList:
        flags = dict(section=section, block=cmds.headsUpDisplay(nextFreeBlock=section), blockSize='small',
                     label=label, labelFontSize='small', dataFontSize='large', command=command)
        if everyFrame:
            # Frame & Timecode Update On Every Redraw, The timeChanged Event Doesn't Fire In An Off Screen Playblast
            flags['attachToRefresh'] = True
        cmds.headsUpDisplay(HUD_PREFIX + key, **flags)
    cmds.headsUpDisplay(HUD_PREFIX + 'camera', section=7, block=cmds.headsUpDisplay(nextFreeBlock=7),
                        blockSize='small', preset='cameraNames', dataFontSize='large', labelFontSize='large')


def removeReviewHUD():
    """
    This function removes the review HUD, Maya's own HUDs are left alone.
    """
    for hud in cmds.headsUpDisplay(listHeadsUpDisplays=True) or []:
        if hud.startswith(HUD_PREFIX):
            cmds.headsUpDisplay(hud, remove=True)


def makePlayblast(suffix='', artist='', status='WIP', version=1, resolution='1280 x 720', hud=True, viewer=True):
    """
    This function makes the playblast of the playback range & puts everything back after.

    :param suffix: Gets text added to the file name i.e. camA gives shot010_camA.mov
    :param artist: Gets the artist name for the HUD, empty uses the user name
    :param status: Gets the status for the HUD i.e. WIP
    :param version: Gets the version for the HUD
    :param resolution: Gets an item of RESOLUTION_LIST
    :param hud: Gets True to burn in the review HUD
    :param viewer: Gets True to open the movie when it is done
    :return: Path of the movie
    """
    folder, sceneName = getSceneInfo()
    fileName = sceneName + ('_' + suffix.strip().replace(' ', '_') if suffix.strip() else '')
    movieFormat, codec = getMovieFormat()
    width, height = getResolution(resolution)
    panel = getModelPanel()
    statusText = '{} v{:03d}'.format(status, int(version))
    artist = artist.strip() or getUserName()

    # Remembers What Gets Changed, So It Can Be Put Back
    hudVisibility = {}
    panelHud = cmds.modelEditor(panel, query=True, hud=True)
    try:
        if hud:
            for name in cmds.headsUpDisplay(listHeadsUpDisplays=True) or []:
                hudVisibility[name] = cmds.headsUpDisplay(name, query=True, visible=True)
                cmds.headsUpDisplay(name, edit=True, visible=False)
            removeReviewHUD()
            addReviewHUD(sceneName, artist, statusText)
        cmds.modelEditor(panel, edit=True, hud=bool(hud))

        start = cmds.playbackOptions(query=True, minTime=True)
        end = cmds.playbackOptions(query=True, maxTime=True)
        flags = dict(filename=os.path.join(folder, fileName).replace('\\', '/'), format=movieFormat,
                     compression=codec, startTime=start, endTime=end, widthHeight=(width, height), percent=100,
                     quality=100, showOrnaments=bool(hud), forceOverwrite=True, offScreen=True, clearCache=True,
                     viewer=bool(viewer), editorPanelName=panel)
        sound = getSound()
        if sound:
            flags['sound'] = sound
        if movieFormat == 'image':
            flags['framePadding'] = 4
        moviePath = cmds.playblast(**flags)
    finally:
        # Puts The HUDs & The Viewport Back
        removeReviewHUD()
        for name, visible in hudVisibility.items():
            if cmds.headsUpDisplay(name, exists=True):
                cmds.headsUpDisplay(name, edit=True, visible=visible)
        cmds.modelEditor(panel, edit=True, hud=panelHud)

    if moviePath:
        print('Playblast saved: {}'.format(moviePath))
        cmds.inViewMessage(amg='Playblast Saved <hl>{}</hl>'.format(os.path.basename(moviePath)), pos='midCenter',
                           font="Cascadia Mono SemiBold", fade=True)
    return moviePath


# Defines Playblast Button Action
def PlayblastButtonPush(*args):
    options = {'suffix': cmds.textFieldGrp('pbSuffix', query=True, text=True),
               'artist': cmds.textFieldGrp('pbArtist', query=True, text=True),
               'status': cmds.optionMenuGrp('pbStatus', query=True, value=True),
               'version': cmds.intFieldGrp('pbVersion', query=True, value1=True),
               'resolution': cmds.optionMenuGrp('pbResolution', query=True, value=True),
               'hud': int(cmds.checkBox('pbHud', query=True, value=True)),
               'viewer': int(cmds.checkBox('pbViewer', query=True, value=True))}
    for key, value in options.items():
        setOption(key, value)
    makePlayblast(**options)


# Defines Close Button Action
def CloseButtonPush(*args):
    if cmds.window(WINDOW_ID, exists=True):
        cmds.deleteUI(WINDOW_ID, window=True)


# Turns The Artist, Status & Version Fields On Or Off With The HUD Check Box
def HudCheckBoxChange(*args):
    state = cmds.checkBox('pbHud', query=True, value=True)
    for control in ['pbArtist', 'pbStatus', 'pbVersion']:
        cmds.control(control, edit=True, enable=state)


def setFieldWidth(group, width):
    """
    This function sets the width of the field inside a control group, option menus size to their longest item
    otherwise.

    :param group: Gets the control group i.e. pbStatus
    :param width: Gets the width
    """
    field = cmds.layout(group, query=True, childArray=True)[-1]
    cmds.control(group + '|' + field, edit=True, width=width)


def mayaPlayblastUI():
    """
    This function creates the Playblast window, styled like Super Clean so every row has the same width.
    """
    CloseButtonPush()  # Check To See If Window Exists

    # Maya Remembers The Old Window Size, So It's Removed
    if cmds.windowPref(WINDOW_ID, exists=True):
        cmds.windowPref(WINDOW_ID, remove=True)

    # Creates Actual Window
    window = cmds.window(WINDOW_ID, title='Make Playblast', resizeToFitChildren=True, sizeable=False, tlb=True)

    # Creates Layout
    cmds.frameLayout(label='Playblast Options', collapsable=False, mw=5, mh=5)
    cmds.columnLayout(width=UI_WIDTH, columnWidth=UI_WIDTH, columnAlign='center', rowSpacing=4)
    cmds.text(label='AnD CGI CC BY-SA 4.0', font='smallPlainLabelFont', width=UI_WIDTH, align='center')
    cmds.separator(h=5, width=UI_WIDTH, style='in')

    # File Options
    # Labels Line Up With The Check Boxes, Fields Fill Up To The Same 30 Pixel Margin On The Right
    fieldWidths = dict(columnWidth2=(LABEL_WIDTH, UI_WIDTH - LABEL_WIDTH - 30), columnAlign2=('left', 'left'),
                       columnAttach=[(1, 'left', 30), (2, 'both', 0)])
    # Menus & Version Share One Shorter Width
    shortWidths = dict(columnWidth2=(LABEL_WIDTH, SHORT_WIDTH), columnAlign2=('left', 'left'),
                       columnAttach=[(1, 'left', 30), (2, 'both', 0)])
    cmds.textFieldGrp('pbSuffix', label='File Suffix', text=getOption('suffix'), placeholderText='Using Shot Name',
                      annotation='Added to the movie name, i.e. camA gives shot010_camA', **fieldWidths)
    cmds.optionMenuGrp('pbResolution', label='Resolution', **shortWidths)
    for item in RESOLUTION_LIST:
        cmds.menuItem(label=item)
    cmds.optionMenuGrp('pbResolution', edit=True, value=getOption('resolution'))
    cmds.separator(h=5, width=UI_WIDTH)

    # HUD Options
    halfWidth = UI_WIDTH // 2
    cmds.rowColumnLayout(numberOfColumns=2, columnWidth=[(1, halfWidth), (2, halfWidth)],
                         columnOffset=[(1, 'left', 30), (2, 'left', 30)])
    cmds.checkBox('pbHud', label='Review HUD', value=getOption('hud'), changeCommand=HudCheckBoxChange)
    cmds.checkBox('pbViewer', label='Open When Done', value=getOption('viewer'))
    cmds.setParent('..')
    cmds.textFieldGrp('pbArtist', label='Artist', text=getOption('artist'), placeholderText='Using User Name',
                      annotation='Empty uses the computer user name', **fieldWidths)
    cmds.optionMenuGrp('pbStatus', label='Status', **shortWidths)
    for item in STATUS_LIST:
        cmds.menuItem(label=item)
    cmds.optionMenuGrp('pbStatus', edit=True, value=getOption('status'))
    cmds.intFieldGrp('pbVersion', label='Version', value1=getOption('version'), **shortWidths)
    for group in ['pbResolution', 'pbStatus', 'pbVersion']:
        setFieldWidth(group, SHORT_WIDTH)
    cmds.separator(h=5, width=UI_WIDTH)

    # Creates Buttons, Two Equal Columns
    cmds.rowLayout(numberOfColumns=2, columnWidth2=(halfWidth, halfWidth),
                   columnAttach2=('both', 'both'), columnOffset2=(2, 2))
    cmds.button(label='Playblast', command=PlayblastButtonPush)
    cmds.button(label='Close', command=CloseButtonPush)
    cmds.setParent('..')
    cmds.text(label='Movies are saved next to the scene file', font='smallPlainLabelFont', width=UI_WIDTH,
              align='center')
    cmds.setParent('..')

    HudCheckBoxChange()

    # Shows Window
    cmds.showWindow(window)


# Opens The Window From The Shelf, Skipped In Batch Mode
if not cmds.about(batch=True):
    mayaPlayblastUI()
