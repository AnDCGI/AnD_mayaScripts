#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# © 2020 AnD CGI This work is licensed under a Creative Commons
# Attribution-ShareAlike 4.0 International License.
"""
Dynamics Quick Selection Set. This tool collects different types of objects* by searching the whole scene user have to 
choose the type of object, click create & the tool will create an quick selection set every quick selection set will 
have a QSS suffix.

*QSS Options are related to FX only
"""

import maya.cmds as cmds  # Importing The Main Maya Python Module

VERSION = 1.0
WINDOW_ID = 'QSSCreate'  # Declaring Window ID
UI_WIDTH = 260
LABEL_WIDTH = 90
OBJECT_TYPES = [' ', 'Fluid Emitter', 'nParticle/Particle Emitter', 'Fluid Container', 'nRigid', 'nCloth',
                'nParticle', 'Rigid Body', 'Legacy Particle', 'Dynamic Constraint', 'Rigid Constraint',
                'Anim Constraint', 'Force Field', 'Nucleus']

# Defines Create Button Action
def CreateButtonPush(*args):
    currentValue = cmds.optionMenu('Object_Type', query=True, value=True)
    nodeList = None
    qssName = None
    notFoundMessage = "{} Not Found!".format(currentValue)
    creationMessage = "Created Quick Selection Set with all <hl>{}</hl>".format(currentValue)
    repetationMessage = "Added to Existing Quick Selection Set with all <hl>{}</hl>".format(currentValue)

    # For Fluid Emitters
    if currentValue == 'Fluid Emitter':
        nodeList = cmds.ls(type='fluidEmitter')
        qssName = 'fluidEmitterQSS'

    # For Particles Emitters
    elif currentValue == 'nParticle/Particle Emitter':
        nodeList = cmds.ls(exactType='pointEmitter')
        qssName = 'particleEmitterQSS'

    # For nRigids
    elif currentValue == 'nRigid':
        nodeList = cmds.ls(type='nRigid')
        qssName = 'nRigidQSS'

    # For Fluid Containers
    elif currentValue == 'Fluid Container':
        nodeList = cmds.ls(type='fluidShape')
        qssName = 'fluidShapeQSS'

    # For Nucleus Solvers
    elif currentValue == 'Nucleus':
        nodeList = cmds.ls(type='nucleus')
        qssName = 'nucleusQSS'

    # For nParticles
    elif currentValue == 'nParticle':
        nodeList = cmds.ls(type='nParticle')
        qssName = 'nParticleQSS'

    # For Force Fields
    elif currentValue == 'Force Field':
        nodeList = cmds.ls(type='field')
        qssName = 'forceFieldQSS'

    # For Legacy Particles
    elif currentValue == 'Legacy Particle':
        nodeList = cmds.ls(exactType='particle')
        qssName = 'ParticleQSS'

    # For nCloths
    elif currentValue == 'nCloth':
        nodeList = cmds.ls(exactType='nCloth')
        qssName = 'nClothQSS'

    # For Dynamic Constraints
    elif currentValue == 'Dynamic Constraint':
        nodeList = cmds.ls(exactType='dynamicConstraint')
        qssName = 'dynamicConstraintQSS'

    # For Rigid Bodies
    elif currentValue == 'Rigid Body':
        nodeList = cmds.ls(exactType='rigidBody')
        qssName = 'rigidBodyQSS'

    # For Rigid Constraints
    elif currentValue == 'Rigid Constraint':
        nodeList = cmds.ls(exactType='rigidConstraint')
        qssName = 'rigidConstraintQSS'

    # For Anim Constraints
    elif currentValue == 'Anim Constraint':
        nodeList = cmds.ls(type='constraint')
        qssName = 'constraintQSS'

    if nodeList:
        cmds.select(nodeList)
        if cmds.objExists(qssName):
            cmds.sets(nodeList, include=qssName)
            cmds.inViewMessage(amg=repetationMessage, pos='midCenter', font="Cascadia Mono SemiBold", fade=True)
        else:
            cmds.sets(name=qssName, text='gCharacterSet')
            cmds.inViewMessage(amg=creationMessage, pos='midCenter', font="Cascadia Mono SemiBold", fade=True)
    else:
        cmds.confirmDialog(title='Warning', icn='warning', message=notFoundMessage, button='Yes I Acknowledge')


# Defines Done Button Action
def DoneButtonPush(*args):
    if cmds.window(WINDOW_ID, exists=True):
        cmds.deleteUI(WINDOW_ID, window=True)


def createLabelRow(label):
    """
    This function starts a row with a label on the left, the control made next fills the rest of the row.

    :param label: Gets the label text
    """
    cmds.rowLayout(numberOfColumns=2, columnWidth2=(LABEL_WIDTH, UI_WIDTH - LABEL_WIDTH),
                   columnAttach=[(1, 'left', 10), (2, 'both', 10)])
    cmds.text(label=label)


def dynamicsQuickSelectionSetUI():
    """
    This function creates the Dynamics Quick Selection Set window, every row has the same width so it stays centered.
    """
    DoneButtonPush()  # Check To See If Window Exists

    # Maya Remembers The Old Window Size, So It's Removed
    if cmds.windowPref(WINDOW_ID, exists=True):
        cmds.windowPref(WINDOW_ID, remove=True)

    # Creates Actual Window GUI
    window = cmds.window(WINDOW_ID, title='FX Quick Selection Set', resizeToFitChildren=True, sizeable=False, tlb=True)

    # Creates Layout
    cmds.frameLayout(label='Dynamics Quick Selection Set Options', collapsable=False, mw=5, mh=5)
    cmds.columnLayout(width=UI_WIDTH, columnWidth=UI_WIDTH, columnAlign='center', rowSpacing=4)
    cmds.text(label='AnD CGI CC BY-SA 4.0', font='smallPlainLabelFont', width=UI_WIDTH, align='center')
    cmds.separator(h=5, width=UI_WIDTH, style='in')

    # Object Type Menu, The Empty First Item Makes Sure A Type Is Picked
    createLabelRow('Object Type')
    cmds.optionMenu('Object_Type', width=UI_WIDTH - LABEL_WIDTH - 20)
    for item in OBJECT_TYPES:
        cmds.menuItem(label=item)
    cmds.setParent('..')
    cmds.separator(h=5, width=UI_WIDTH)

    # Creates Buttons, Two Equal Columns
    halfWidth = UI_WIDTH // 2
    cmds.rowLayout(numberOfColumns=2, columnWidth2=(halfWidth, halfWidth),
                   columnAttach2=('both', 'both'), columnOffset2=(2, 2))
    cmds.button(label='Create', command=CreateButtonPush)
    cmds.button(label='Done', command=DoneButtonPush)
    cmds.setParent('..')
    cmds.setParent('..')

    # Shows Window
    cmds.showWindow(window)


# Opens The Window From The Shelf, Skipped In Batch Mode
if not cmds.about(batch=True):
    dynamicsQuickSelectionSetUI()
