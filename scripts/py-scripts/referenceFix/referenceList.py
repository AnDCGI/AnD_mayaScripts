#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# © 2022 AnD CGI This work is licensed under a Creative Commons
# Attribution-ShareAlike 4.0 International License.
"""
Reference Error Checker. Scans every Maya ASCII file inside a folder & checks if all their references come from the
given reference root, i.e. the studio's asset drive. A "<file> - FAIL.txt" with the wrong reference paths is written
next to every file that has one, a "<file> - PASS.txt" next to the files that are fine.

Maya (Slow) opens every file in Maya, Python (Fast) reads the files as text without opening them.
"""

import os
import re

import maya.cmds as cmds  # Importing The Main Maya Python Module

VERSION = '1.0.1'
WINDOW_ID = 'RefError'  # Declaring Window ID


# Defines Folder Button Actions, Cancelling The Dialog Keeps The Old Path
def LoadMayaFilesDir(*args):
    fDir = cmds.fileDialog2(dialogStyle=2,
                            caption='Select Maya Files Directory',
                            fileMode=3,
                            okCaption='Accept',
                            returnFilter=True)
    if fDir:
        cmds.textFieldGrp('Path_Text', text=fDir[0], e=1)


def ReferenceFilesDir(*args):
    rDir = cmds.fileDialog2(dialogStyle=2,
                            caption='Select Reference Files Directory',
                            fileMode=3,
                            okCaption='Accept',
                            returnFilter=True)
    if rDir:
        cmds.textFieldGrp('Ref_Text', text=rDir[0], e=1)


# Lists Every Maya ASCII File Inside The Folder & Its Sub Folders
def FindMayaFiles(filesDir):
    filePaths = []
    filesDir = os.path.join(filesDir, '')
    for dirpath, dirnames, filenames in os.walk(filesDir):
        for filename in filenames:
            if filename.endswith('.ma'):
                filePaths.append(os.path.join(dirpath, filename))
    return filePaths


def SearchReturnLines(listPath, searchString):
    """
    This function finds the lines that start a command i.e. "file ", a command can go on in the next line.

    :param listPath: Gets the Maya ASCII file
    :param searchString: Gets the text to look for
    :return: List of found lines, joined with their next line when the command goes on
    """
    resultLines = []
    with open(listPath, 'r', errors='replace') as mayaFile:
        lines = mayaFile.readlines()
        for i, line in enumerate(lines):
            if searchString in line:
                if (i + 1) < len(lines) and not lines[i + 1].startswith(searchString):
                    resultLines.append(line.strip() + ' ' + lines[i + 1])
                else:
                    resultLines.append(line.strip())
    return resultLines


def WriteReport(mayaFile, refPaths, refrDir):
    """
    This function writes the PASS or FAIL report next to the Maya file.

    :param mayaFile: Gets the checked Maya file
    :param refPaths: Gets the reference paths found in it
    :param refrDir: Gets the reference root every path should start with
    """
    failList = [ref for ref in refPaths if refrDir not in ref]
    if failList:
        with open(mayaFile[:-3] + ' - FAIL.txt', 'w') as refList:
            refList.write('\n'.join(failList) + '\n')
    elif refPaths:
        open(mayaFile[:-3] + ' - PASS.txt', 'w').close()


# Defines Close Button Action
def CloseButtonPush(*args):
    if cmds.window(WINDOW_ID, exists=True):
        cmds.deleteUI(WINDOW_ID, window=True)


# Defines Run Button Action
def RunButtonPush(*args):
    currentValue = cmds.radioButtonGrp('Radio_Type', query=True, select=True)
    filesDir = cmds.textFieldGrp('Path_Text', query=True, text=True)
    refrDir = cmds.textFieldGrp('Ref_Text', query=True, text=True)

    if filesDir != '' and refrDir != '':
        # Builds The List Of Maya ASCII Files To Check
        fp = FindMayaFiles(filesDir)

        # Option 1 Opens Each File In Maya, It's Slower But Reads References Exactly As Maya Does
        if currentValue == 1:
            promptValue = cmds.file(q=True, prompt=True)  # Warning Or PopUp Message Option
            cmds.file(prompt=False)  # Warning Or PopUp Message Off

            for fi in fp:
                refNodes = []

                cmds.file(new=True, force=True)
                cmds.file(fi, open=True, force=True, loadReferenceDepth='none', buildLoadSettings=False)

                # Collects The Reference Nodes That Are Actual File References
                for node in cmds.ls(type='reference'):
                    if 'sharedReferenceNode' in node:
                        continue
                    if '_UNKNOWN_REF_NODE_' in node:
                        continue
                    else:
                        refNodes.append(node)

                # Writes The Wrong Reference Paths Into The FAIL Report
                WriteReport(fi, [cmds.referenceQuery(ref, filename=True) for ref in refNodes], refrDir)

            cmds.file(prompt=promptValue)  # Warning Or PopUp Message Back On
            cmds.confirmDialog(title='Reference Error Checker',
                               message='Process Completed',
                               messageAlign='center',
                               button=['OK'],
                               defaultButton='Yes',
                               dismissString='No',
                               parent=WINDOW_ID)

        elif currentValue == 2:
            cmds.warning('Find/Replace is not ready yet, use Maya (Slow) or Python (Fast)')

        elif currentValue == 3:
            # Option 3 Reads The Maya ASCII File As Text, It's Faster & Doesn't Open The Scene
            for fi in fp:
                matchedList = []

                searchOutput = SearchReturnLines(fi, 'file ')

                for lines in searchOutput:
                    match = re.search(r'"([^"]*)"(?=;)', lines)
                    if match:
                        lastQuotedText = match.group(1)
                        matchedList.append(lastQuotedText)
                    else:
                        print("Possible Reference Pattern Error While Opening File as Text")

                matchedList = list(set(matchedList))  # Removing Duplicate Entries
                WriteReport(fi, matchedList, refrDir)
            cmds.confirmDialog(title='Reference Error Checker',
                               message='Process Completed',
                               messageAlign='center',
                               button=['OK'],
                               defaultButton='Yes',
                               dismissString='No',
                               parent=WINDOW_ID)

    else:
        cmds.inViewMessage(assistMessage='<h1>Please Provide Valid Path</h1>',
                           position='midCenter',
                           font="Cascadia Mono SemiBold",
                           fade=True,
                           alpha=0.0)


def referenceListUI():
    """
    This function creates the Reference Error Checker window.
    """
    CloseButtonPush()  # Check To See If Window Exists

    # Creates Actual Window
    cmds.window(WINDOW_ID,
                         title='Reference Error Checker | v' + VERSION,
                         width=375,
                         height=180,
                         tlb=True,
                         sizeable=False)

    # Creates Layout
    cmds.frameLayout(label='Reference Error Options', collapsable=False, mw=5, mh=5)
    cmds.text(label='AnD CGI CC BY-SA 4.0', font='smallPlainLabelFont')
    cmds.setParent('..')
    cmds.rowColumnLayout(numberOfColumns=3, columnAttach=(1, 'both', 0), columnWidth=[(1, 100), (2, 250), (3, 25)])
    cmds.text(label='Files Directory', font='boldLabelFont')
    cmds.textFieldGrp('Path_Text', width=100, placeholderText='Paste Maya Files Directory Here', text='')
    cmds.iconTextButton(style='iconOnly', image1='fileOpen.png', label='Browse',
                        annotation='Pick the Maya files folder', command=LoadMayaFilesDir)
    cmds.setParent('..')
    cmds.rowColumnLayout(numberOfColumns=3, columnAttach=(1, 'both', 0), columnWidth=[(1, 100), (2, 250), (3, 25)])
    cmds.text(label='Reference Root', font='boldLabelFont')
    cmds.textFieldGrp('Ref_Text', width=100, placeholderText='Paste Reference Root Path Here', text='')
    cmds.iconTextButton(style='iconOnly', image1='fileOpen.png', label='Browse',
                        annotation='Pick the reference root folder', command=ReferenceFilesDir)
    cmds.setParent('..')
    cmds.rowLayout(numberOfColumns=4)
    cmds.text(label='', width=25)
    cmds.radioButtonGrp('Radio_Type',
                        labelArray3=['Maya (Slow)', 'Find/Replace', 'Python (Fast)'],
                        numberOfRadioButtons=3,
                        enable=True,
                        select=1)
    cmds.setParent('..')
    cmds.separator(h=5)
    cmds.rowLayout(numberOfColumns=4)
    cmds.text(label='', width=87)
    cmds.button(label='Run', width=100, command=RunButtonPush)
    cmds.button(label='Close', width=100, command=CloseButtonPush)
    cmds.text(label='', width=87)
    cmds.setParent('..')
    cmds.showWindow()


# Opens The Window From The Shelf, Skipped In Batch Mode
if not cmds.about(batch=True):
    referenceListUI()
