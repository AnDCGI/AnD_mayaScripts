#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# © 2026 AnD CGI This work is licensed under a Creative Commons
# Attribution-ShareAlike 4.0 International License.
"""
AnD CGI Maya Scripts Installer. This script is called by install.mel when it's dropped on the Maya viewport, it
writes a module file i.e. andCGIScripts.mod into the user's Maya modules folder pointing at this repository, so the
AnDCGI shelf & every tool loads on every Maya start, on any system & for any user name. The shelf is also loaded right
away, no restart needed.

Disclaimer! The module file points at the folder the repository is in now, run the installer again after moving it
"""

import os
import sys

import maya.cmds as cmds  # Importing The Main Maya Python Module
import maya.mel as mel  # Importing The Mel Python Wrapper Module

MODULE_NAME = 'andCGIScripts'
MODULE_VERSION = '1.0'
SHELF_NAME = 'AnDCGI'


def getModulesFolder():
    """
    This function gets the user's Maya modules folder i.e. Documents/maya/modules, it's read by every Maya version.

    :return: Path of the modules folder
    """
    return os.path.join(cmds.internalVar(userAppDir=True), 'modules').replace('\\', '/')


def writeModFile(repoRoot):
    """
    This function writes the module file with the full path of the repository.

    :param repoRoot: Gets the repository folder
    :return: Path of the written module file & the repository path the old module file had, if there was one
    """
    modFolder = getModulesFolder()
    if not os.path.isdir(modFolder):
        os.makedirs(modFolder)
    modFile = modFolder + '/' + MODULE_NAME + '.mod'

    # Reads The Old Module File, To Tell The User Where It Was Pointing
    oldRoot = None
    if os.path.isfile(modFile):
        with open(modFile, 'r') as oldFile:
            firstLine = oldFile.readline().split(None, 3)
            if len(firstLine) == 4:
                oldRoot = firstLine[3].strip()

    # Same Lines As The Repository's andCGIScripts.mod, Only With The Full Path
    with open(modFile, 'w') as newFile:
        newFile.write('+ {} {} {}\n'.format(MODULE_NAME, MODULE_VERSION, repoRoot))
        newFile.write('MAYA_SHELF_PATH+:=prefs/shelf\n')
        newFile.write('[r] scripts: scripts\n')
    return modFile, oldRoot


def findOtherModFiles(modFile):
    """
    This function looks for other andCGIScripts module files on the module path, i.e. an old copy inside the Maya
    install folder. Those can point at a wrong folder & load before this one.

    :param modFile: Gets the module file that has been written, it's not listed
    :return: List of other module files
    """
    otherList = []
    for folder in os.environ.get('MAYA_MODULE_PATH', '').split(os.pathsep):
        otherFile = os.path.join(folder, MODULE_NAME + '.mod').replace('\\', '/')
        if os.path.isfile(otherFile) and os.path.normcase(otherFile) != os.path.normcase(modFile):
            otherList.append(otherFile)
    return otherList


def loadForThisSession(repoRoot):
    """
    This function adds the script & icon folders for the open Maya, then loads the AnDCGI shelf.
    From the next Maya start the module file does all of this.

    :param repoRoot: Gets the repository folder
    """
    os.environ['AND_MAYA_REPO_ROOT'] = repoRoot

    # Adds The Scripts Folder & Every Tool Folder Inside py-scripts
    pyScripts = repoRoot + '/scripts/py-scripts'
    pathList = [repoRoot + '/scripts', pyScripts]
    pathList += [pyScripts + '/' + name for name in sorted(os.listdir(pyScripts))
                 if os.path.isdir(os.path.join(pyScripts, name))]
    for path in pathList:
        if path not in sys.path:
            sys.path.insert(0, path)

    # Adds The Icons Folder To Maya's Icon Lookup
    iconPaths = [path for path in os.environ.get('XBMLANGPATH', '').split(os.pathsep) if path]
    if repoRoot + '/icons' not in iconPaths:
        os.environ['XBMLANGPATH'] = os.pathsep.join([repoRoot + '/icons'] + iconPaths)

    # Shelves Only Exist In The Maya Window
    if cmds.about(batch=True):
        return
    if cmds.shelfLayout(SHELF_NAME, exists=True):
        cmds.deleteUI(SHELF_NAME)
    mel.eval('loadNewShelf("{}/prefs/shelf/shelf_{}.mel")'.format(repoRoot, SHELF_NAME))


def installAnDCGI(repoRoot):
    """
    This function installs the AnD CGI Maya Scripts from the given repository folder.

    :param repoRoot: Gets the repository folder, install.mel sends its own folder
    :return: Path of the written module file
    """
    repoRoot = os.path.abspath(repoRoot).replace('\\', '/')
    shelfFile = '{}/prefs/shelf/shelf_{}.mel'.format(repoRoot, SHELF_NAME)
    if not os.path.isfile(shelfFile):
        raise RuntimeError("This doesn't look like the AnD_mayaScripts folder, {} is missing".format(shelfFile))

    modFile, oldRoot = writeModFile(repoRoot)
    loadForThisSession(repoRoot)
    otherList = findOtherModFiles(modFile)

    # Builds The Message For The User
    message = 'AnD CGI Maya Scripts installed from:\n{}\n\nModule file:\n{}'.format(repoRoot, modFile)
    if oldRoot and os.path.normcase(oldRoot) != os.path.normcase(repoRoot):
        message += '\n\nIt was pointing at:\n{}'.format(oldRoot)
    if otherList:
        message += ('\n\nOther andCGIScripts.mod files were found, those can load an old or wrong path. '
                    'Delete them if they are old copies:\n' + '\n'.join(otherList))
    message += '\n\nRun the installer again if the AnD_mayaScripts folder is moved.'
    print(message)

    if not cmds.about(batch=True):
        cmds.confirmDialog(title='AnD CGI Installer', message=message, button='Done',
                           icn='warning' if otherList else 'information')
        cmds.inViewMessage(amg='AnD CGI <hl>Installed</hl>', pos='midCenter', font="Cascadia Mono SemiBold",
                           fade=True)
    return modFile
