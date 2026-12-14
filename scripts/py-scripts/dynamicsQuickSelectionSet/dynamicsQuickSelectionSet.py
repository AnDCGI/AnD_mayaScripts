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


def dynamicsQuickSelectionSetUI():
    """
    This function creates the Dynamics Quick Selection Set window.
    """
    DoneButtonPush()  # Check To See If Window Exists

    # Creates Actual Window GUI
    cmds.window(WINDOW_ID, title='FX Quick Selection Set', resizeToFitChildren=True, sizeable=False, tlb=True)

    # Creates Layout
    cmds.frameLayout(label='Dynamics Quick Selection Set Options', collapsable=False, mw=5, mh=5)
    cmds.text(label='AnD CGI CC BY-SA 4.0', font='smallPlainLabelFont')
    cmds.columnLayout()
    cmds.optionMenu('Object_Type', label='Object Type')
    cmds.menuItem(label=" ")
    cmds.menuItem(label='Fluid Emitter')
    cmds.menuItem(label='nParticle/Particle Emitter')
    cmds.menuItem(label='Fluid Container')
    cmds.menuItem(label='nRigid')
    cmds.menuItem(label='nCloth')
    cmds.menuItem(label='nParticle')
    cmds.menuItem(label='Rigid Body')
    cmds.menuItem(label='Legacy Particle')
    cmds.menuItem(label='Dynamic Constraint')
    cmds.menuItem(label='Rigid Constraint')
    cmds.menuItem(label='Anim Constraint')
    cmds.menuItem(label='Force Field')
    cmds.menuItem(label='Nucleus')

    # Creates Buttons
    cmds.rowLayout(numberOfColumns=2, columnWidth2=(117, 117), columnAttach=[(1, 'both', 0), (2, 'both', 0)])
    cmds.button(label='Create', command=CreateButtonPush)
    cmds.button(label='Done', command=DoneButtonPush)

    # Shows Window
    cmds.showWindow()


# Opens The Window From The Shelf, Skipped In Batch Mode
if not cmds.about(batch=True):
    dynamicsQuickSelectionSetUI()
