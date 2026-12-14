#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# © 2021 AnD CGI This work is licensed under a Creative Commons
# Attribution-ShareAlike 4.0 International License.
"""
Super Clean File. This tool opens a pop-up window to strip unwanted data out of the open Maya scene, every option
can be run on its own. Name spaces & unknown plugins are on by default, everything else changes the scene a lot, so
the tool asks before running those. A full run can be undone with a single Ctrl+Z.

The tool uses the small helper scripts from their own folders, cleanNameSpace, cleanUnknwonPlugins & ai_MtoA, the
rest of the clean up is done here. It can also be run without the window, i.e.

    import superClean
    superClean.runSuperClean({'unknownPlugins': True, 'aovMode': 'Disable AOV'})

Disclaimer! Referenced nodes are skipped, use Import References to clean those as well
"""

import random

import maya.cmds as cmds  # Importing The Main Maya Python Module
import maya.mel as mel  # Importing The Mel Python Wrapper Module

import aiDeleteAOV  # Importing The Helper Scripts From Their Own Folders
import aiDisableAOV
import cleanNameSpace
import cleanUnknwonPlugins

VERSION = 1.0
WINDOW_ID = 'SuperClean'  # Declaring Window ID
UI_WIDTH = 340  # Declaring Window Width, Every Row Uses It

# Declaring The Options, Key : (Label, Default Value, Asks Before Running)
OPTIONS = {
    'nameSpaces': ('Name Spaces', True, False),
    'unknownPlugins': ('Unknown Plugins', True, False),
    'importReferences': ('Import All References', False, True),
    'emptyTransforms': ('Empty Transforms', False, True),
    'displayLayers': ('Display Layers', False, True),
    'renderLayers': ('Render Layers', False, True),
    'materials': ('Materials', False, True),
    'textures': ('Textures', False, True),
    'utilities': ('Utilities', False, True),
    'lights': ('Lights', False, True),
    'unusedNodes': ('Unused Nodes', False, True),
    'basicShader': ('Assign Basic Shader', False, True),
}
AOV_MODES = ['None', 'Disable AOV', 'Delete AOV']
GEOMETRY_TYPES = ['mesh', 'nurbsSurface', 'subdiv']


# Checks If A Node Can Be Deleted, Default, Locked & Referenced Nodes Are Kept
def getDeletable(nodeList):
    defaultNodes = set(cmds.ls(defaultNodes=True) or [])
    deletableList = []
    for node in dict.fromkeys(nodeList or []):  # Removes Repeats, Keeps The Order
        if node in defaultNodes or not cmds.objExists(node):
            continue
        if cmds.lockNode(node, query=True, lock=True)[0]:
            continue
        if cmds.referenceQuery(node, isNodeReferenced=True):
            continue
        deletableList.append(node)
    return deletableList


# Deletes Nodes One By One, So One Failure Doesn't Stop The Rest
def deleteNodes(nodeList):
    removedList = []
    for node in nodeList:
        if not cmds.objExists(node):  # Already Gone With Something Deleted Earlier
            continue
        try:
            cmds.delete(node)
            removedList.append(node)
        except (RuntimeError, ValueError) as error:
            cmds.warning("Could not delete {}: {}".format(node, error))
    return removedList


# Checks The Node Type Classification i.e. utility/general, light, texture/2d
def hasClassification(nodeType, classType):
    for classification in cmds.getClassification(nodeType) or []:
        for part in classification.split(':'):
            if part == classType or part.startswith(classType + '/'):
                return True
    return False


def getClassified(classType, nodeList):
    nodeTypes = {}
    for node in nodeList or []:
        nodeTypes.setdefault(cmds.nodeType(node), []).append(node)
    classifiedList = []
    for nodeType, nodes in nodeTypes.items():
        if hasClassification(nodeType, classType):
            classifiedList.extend(nodes)
    return classifiedList


def handleAOV(aovMode):
    """
    This function disables or deletes Arnold AOVs using the ai_MtoA helper scripts.

    :param aovMode: Gets one of the AOV_MODES i.e. None, Disable AOV, Delete AOV
    :return: List of changed AOV nodes
    """
    # Arnold Might Not Be Loaded, Then There Is Nothing To Do
    if aovMode == 'None' or 'aiAOV' not in (cmds.ls(nodeTypes=True) or []):
        return []
    if aovMode == 'Disable AOV':
        return aiDisableAOV.disableAOV()
    return aiDeleteAOV.deleteAOV()


def deleteDisplayLayers():
    layerList = [layer for layer in cmds.ls(type='displayLayer') or [] if layer.split(':')[-1] != 'defaultLayer']
    return deleteNodes(getDeletable(layerList))


def deleteRenderLayers():
    """
    This function deletes Render Setup layers & legacy render layers, then switches back to the master layer.

    :return: List of deleted render layers
    """
    removedList = []

    # Render Setup Layers Has To Be Deleted Through Render Setup
    try:
        import maya.app.renderSetup.model.renderLayer as renderLayer
        import maya.app.renderSetup.model.renderSetup as renderSetup

        rsInstance = renderSetup.instance()
        rsLayers = rsInstance.getRenderLayers()
        if rsLayers:
            rsInstance.switchToLayer(rsInstance.getDefaultRenderLayer())
        for layer in rsLayers:
            layerName = layer.name()
            rsInstance.detachRenderLayer(layer)
            renderLayer.delete(layer)
            removedList.append(layerName)
    except Exception as error:  # Render Setup Is Optional, Never Stops The Clean Up
        cmds.warning("Render Setup layers were not cleaned: {}".format(error))

    # Legacy Render Layers
    try:
        cmds.editRenderLayerGlobals(currentRenderLayer='defaultRenderLayer')
    except RuntimeError:
        pass
    layerList = [layer for layer in cmds.ls(type='renderLayer') or []
                 if layer.split(':')[-1] != 'defaultRenderLayer']
    removedList += deleteNodes(getDeletable(layerList))
    if cmds.objExists('defaultRenderLayer'):
        cmds.setAttr('defaultRenderLayer.renderable', 1)
    return removedList


def deleteLights():
    """
    This function deletes Maya & renderer lights i.e. Arnold lights, with their transforms.

    :return: List of deleted lights
    """
    lightList = set(cmds.ls(lights=True) or [])
    lightList.update(getClassified('light', cmds.ls(shapes=True)))
    targetList = []
    for light in getDeletable(sorted(lightList)):
        parent = (cmds.listRelatives(light, parent=True, fullPath=True) or [None])[0]
        children = []
        if parent:
            children = cmds.listRelatives(parent, children=True, fullPath=True) or []
        # Deletes The Whole Transform, Unless Something Else Lives Under It
        targetList.append(parent if len(children) == 1 else light)
    return deleteNodes(getDeletable(targetList))


def getGeometry():
    return cmds.ls(type=GEOMETRY_TYPES, noIntermediate=True, long=True) or []


def clearFaceAssignments(shape, orphansOnly=False):
    """
    This function removes per face shader assignments i.e. f[0:301], so a shader assigned to the whole object shows
    on every face. Per face groups of deleted shaders are left behind on the shape & those faces show up green.
    Groups used by other sets i.e. a quick selection set of faces are kept.

    :param shape: Gets the geometry shape
    :param orphansOnly: If True, only removes groups whose shading group has been deleted
    :return: True if any per face group was removed
    """
    removed = False
    # The First Instance Only Exists Through Its Connections On Some Files, So It's Always Checked
    for instanceIndex in cmds.getAttr(shape + '.instObjGroups', multiIndices=True) or [0]:
        instancePlug = '{}.instObjGroups[{}]'.format(shape, instanceIndex)
        for index in cmds.getAttr(instancePlug + '.objectGroups', multiIndices=True) or []:
            groupPlug = '{}.objectGroups[{}]'.format(instancePlug, index)
            setList = cmds.listConnections(groupPlug, source=False, destination=True, type='objectSet') or []
            if any(cmds.nodeType(item) != 'shadingEngine' for item in setList):
                continue
            if orphansOnly and setList:
                continue
            cmds.removeMultiInstance(groupPlug, b=True)  # Also Breaks Its Connections
            removed = True
    return removed


# Checks If A Shape Has A Shader On The Whole Object Or On Some Faces, Other Connections To A Shading Group
# i.e. Old Component Plugs Don't Count, Those Don't Shade Anything
def isShaded(shape):
    if cmds.listConnections(shape + '.instObjGroups[0]', source=False, destination=True, type='shadingEngine'):
        return True
    for index in cmds.getAttr(shape + '.instObjGroups[0].objectGroups', multiIndices=True) or []:
        groupPlug = '{}.instObjGroups[0].objectGroups[{}]'.format(shape, index)
        if cmds.listConnections(groupPlug, source=False, destination=True, type='shadingEngine'):
            return True
    return False


# Puts Geometry That Lost Its Shading Group Back On lambert1
def assignDefaultShader():
    unshadedList = []
    for shape in getGeometry():
        # Faces Of Deleted Shaders Are Still In Their Old Groups With No Shading Group
        if clearFaceAssignments(shape, orphansOnly=True) or not isShaded(shape):
            unshadedList.append(shape)
    if unshadedList:
        cmds.sets(unshadedList, edit=True, forceElement='initialShadingGroup')
    return unshadedList


def deleteMaterials():
    engineList = cmds.ls(type='shadingEngine') or []
    materialList = cmds.ls(materials=True) or []
    removedList = deleteNodes(getDeletable(engineList + materialList))
    assignDefaultShader()
    return removedList


def deleteTextures():
    return deleteNodes(getDeletable(cmds.ls(textures=True)))


def deleteUtilities():
    """
    This function deletes Hypershade utility nodes, Arnold render setting nodes are kept.
    Maya 2026 classifies math nodes i.e. multiplyDivide as math, Hypershade still lists those under Utilities.

    :return: List of deleted utility nodes
    """
    allNodes = cmds.ls()
    utilityList = [node for node in getClassified('utility', allNodes) + getClassified('math', allNodes)
                   if not cmds.nodeType(node).startswith(('aiAOV', 'aiOptions'))
                   and not node.startswith('defaultArnold')]
    return deleteNodes(getDeletable(utilityList))


# Same As Hypershade > Edit > Delete Unused Nodes
def deleteUnusedNodes():
    beforeList = set(cmds.ls())
    mel.eval('MLdeleteUnused')
    return sorted(beforeList - set(cmds.ls()))


def deleteEmptyTransforms():
    """
    This function deletes transforms with no children & no connections, then repeats as parents become empty.

    :return: List of deleted transforms
    """
    removedList = []
    while True:
        emptyList = []
        for node in cmds.ls(type='transform', long=True) or []:
            # Joints, Constraints Etc. Are Also Transforms, Only Plain Groups Are Checked
            if cmds.nodeType(node) != 'transform' or cmds.listRelatives(node, children=True):
                continue
            # Skips Nulls That Are Driving Or Driven By Something
            connections = cmds.listConnections(node, source=True, destination=True) or []
            if any(cmds.nodeType(item) != 'displayLayer' for item in connections):
                continue
            emptyList.append(node)
        deletedList = deleteNodes(getDeletable(emptyList))
        if not deletedList:
            return removedList
        removedList += deletedList


def assignBasicShader():
    """
    This function creates a Lambert with a random color & assigns it to every geometry in the scene.
    The shader gets a random number i.e. basicShader_404, as basicShader is a pretty common name.

    :return: List with the created shader
    """
    geometryList = getGeometry()
    if not geometryList:
        return []

    # Picks A Number That Isn't Used By Any Node Yet
    shaderName = "basicShader_{}".format(random.randint(100, 999))
    while cmds.objExists(shaderName) or cmds.objExists(shaderName + "SG"):
        shaderName = "basicShader_{}".format(random.randint(100, 999))

    # Per Face Assignments Would Keep Showing Their Old Shaders, So Those Are Cleared First
    for shape in geometryList:
        clearFaceAssignments(shape)

    sha = cmds.shadingNode('lambert', asShader=True, name=shaderName)
    sg = cmds.sets(empty=True, renderable=True, noSurfaceShader=True, name=sha + "SG")
    cmds.setAttr(sha + ".color", random.uniform(0.0, 1.0), random.uniform(0.0, 1.0), random.uniform(0.0, 1.0),
                 type='double3')
    cmds.connectAttr(sha + ".outColor", sg + ".surfaceShader", f=True)
    cmds.sets(geometryList, e=True, forceElement=sg)
    return [sha]


# Declaring The Run Order, References Are Imported First So Their AOVs & Name Spaces Can Be Cleaned,
# Empty Transforms Comes After Lights So Emptied Light Groups Are Caught As Well
STEPS = [
    ('unknownPlugins', 'Unknown Plugins', cleanUnknwonPlugins.cleanUnknownPlugins),
    ('importReferences', 'References Imported', aiDeleteAOV.importReferences),
    ('aovMode', 'AOVs', None),
    ('nameSpaces', 'Name Spaces', cleanNameSpace.cleanNameSpace),
    ('displayLayers', 'Display Layers', deleteDisplayLayers),
    ('renderLayers', 'Render Layers', deleteRenderLayers),
    ('lights', 'Lights', deleteLights),
    ('materials', 'Materials', deleteMaterials),
    ('textures', 'Textures', deleteTextures),
    ('utilities', 'Utilities', deleteUtilities),
    ('unusedNodes', 'Unused Nodes', deleteUnusedNodes),
    ('emptyTransforms', 'Empty Transforms', deleteEmptyTransforms),
    ('basicShader', 'Basic Shader', assignBasicShader),
]


def runSuperClean(options=None):
    """
    This function runs the selected clean up steps as one undo chunk & prints what has been changed.

    :param options: Gets a dict of OPTIONS keys set to True/False & 'aovMode' set to one of the AOV_MODES,
                    missing keys use the default values
    :return: List of (label, changed nodes) for every step that ran
    """
    settings = {key: value[1] for key, value in OPTIONS.items()}
    settings['aovMode'] = 'None'
    unknownKeys = set(options or {}) - set(settings)
    if unknownKeys:
        raise ValueError("Unknown options: {}".format(sorted(unknownKeys)))
    settings.update(options or {})
    if settings['aovMode'] not in AOV_MODES:
        raise ValueError("aovMode has to be one of {}".format(AOV_MODES))

    report = []
    cmds.undoInfo(openChunk=True, chunkName='SuperClean')
    try:
        for key, label, step in STEPS:
            if key == 'aovMode':
                if settings['aovMode'] != 'None':
                    report.append((settings['aovMode'], handleAOV(settings['aovMode'])))
            elif settings[key]:
                report.append((label, step()))
    finally:
        cmds.undoInfo(closeChunk=True)

    # Prints What Has Been Changed On The Script Editor
    for label, nodeList in report:
        print("Super Clean | {}: {}".format(label, len(nodeList)))
        for node in nodeList:
            print("    " + node)
    return report


# Gets The Options From The Window
def getUIOptions():
    settings = {key: cmds.checkBox('sc_' + key, query=True, value=True) for key in OPTIONS}
    settings['aovMode'] = AOV_MODES[cmds.radioButtonGrp('sc_aovMode', query=True, select=True) - 1]
    return settings


# Defines All & None Button Action
def SetAllButtonPush(value, *args):
    for key in OPTIONS:
        cmds.checkBox('sc_' + key, edit=True, value=value)
    cmds.radioButtonGrp('sc_aovMode', edit=True, select=3 if value else 1)


# Defines Run Button Action
def RunButtonPush(*args):
    settings = getUIOptions()
    if not any(settings[key] for key in OPTIONS) and settings['aovMode'] == 'None':
        cmds.inViewMessage(amg='Select at least one option', pos='midCenter', font="Cascadia Mono SemiBold",
                           fade=True)
        return

    # Asks Before Running The Options That Changes The Scene A Lot
    askList = [OPTIONS[key][0] for key in OPTIONS if settings[key] and OPTIONS[key][2]]
    if settings['aovMode'] == 'Delete AOV':
        askList.append('Delete AOV')
    if askList:
        confirm = cmds.confirmDialog(title='Super Clean', icn='warning',
                                     message="This will change the open scene:\n\n  - {}\n\n"
                                             "Save the scene first. Ctrl+Z undoes the clean up, "
                                             "imported references might not undo cleanly."
                                             .format('\n  - '.join(askList)),
                                     button=['Run', 'Cancel'], defaultButton='Cancel', cancelButton='Cancel',
                                     dismissString='Cancel')
        if confirm != 'Run':
            return

    report = runSuperClean(settings)
    summary = ' | '.join('{}: {}'.format(label, len(nodeList)) for label, nodeList in report)
    cmds.inViewMessage(amg='Super Clean Done <hl>{}</hl>'.format(summary), pos='midCenter',
                       font="Cascadia Mono SemiBold", fade=True)


# Defines Close Button Action
def CloseButtonPush(*args):
    if cmds.window(WINDOW_ID, exists=True):
        cmds.deleteUI(WINDOW_ID, window=True)


# Creates Check Boxes In Two Columns, Each Column Gets Half Of The Window
def createCheckBoxes(keyList):
    halfWidth = UI_WIDTH // 2
    cmds.rowColumnLayout(numberOfColumns=2, columnWidth=[(1, halfWidth), (2, halfWidth)],
                         columnOffset=[(1, 'left', 30), (2, 'left', 30)], rowSpacing=[(1, 2)])
    for key in keyList:
        cmds.checkBox('sc_' + key, label=OPTIONS[key][0], value=OPTIONS[key][1])
    cmds.setParent('..')


def superCleanUI():
    """
    This function creates the Super Clean window, every row has the same width so the window stays centered.
    """
    CloseButtonPush()  # Check To See If Window Exists

    # Maya Remembers The Old Window Size, Which Leaves An Empty Space On The Right, So It's Removed
    if cmds.windowPref(WINDOW_ID, exists=True):
        cmds.windowPref(WINDOW_ID, remove=True)

    # Creates Actual Window
    window = cmds.window(WINDOW_ID, title='Super Clean File', resizeToFitChildren=True, sizeable=False, tlb=True)

    # Creates Layout
    cmds.frameLayout(label='Super Clean Options', collapsable=False, mw=5, mh=5)
    cmds.columnLayout(width=UI_WIDTH, columnWidth=UI_WIDTH, columnAlign='center', rowSpacing=4)
    cmds.text(label='AnD CGI CC BY-SA 4.0', font='smallPlainLabelFont', width=UI_WIDTH, align='center')
    cmds.separator(h=5, width=UI_WIDTH, style='in')

    # Scene Options
    createCheckBoxes(['nameSpaces', 'unknownPlugins', 'importReferences', 'emptyTransforms'])
    cmds.separator(h=5, width=UI_WIDTH)

    # Render Options
    cmds.radioButtonGrp('sc_aovMode', label='Arnold AOV', labelArray3=AOV_MODES, numberOfRadioButtons=3, select=1,
                        columnWidth4=(110, 60, 85, 85), columnAlign=(1, 'left'),
                        columnAttach=(1, 'left', 30))
    createCheckBoxes(['displayLayers', 'renderLayers'])
    cmds.separator(h=5, width=UI_WIDTH)

    # Hypershade Options
    createCheckBoxes(['materials', 'textures', 'utilities', 'lights', 'unusedNodes', 'basicShader'])
    cmds.separator(h=5, width=UI_WIDTH)

    # Creates Buttons, Four Equal Columns
    buttonWidth = UI_WIDTH // 4
    cmds.rowLayout(numberOfColumns=4, columnWidth4=(buttonWidth, buttonWidth, buttonWidth, buttonWidth),
                   columnAttach4=('both', 'both', 'both', 'both'), columnOffset4=(2, 2, 2, 2))
    cmds.button(label='All', command=lambda *args: SetAllButtonPush(True))
    cmds.button(label='None', command=lambda *args: SetAllButtonPush(False))
    cmds.button(label='Run', command=RunButtonPush)
    cmds.button(label='Close', command=CloseButtonPush)
    cmds.setParent('..')
    cmds.text(label='Referenced nodes are skipped, import references to clean those',
              font='smallPlainLabelFont', width=UI_WIDTH, align='center')
    cmds.setParent('..')

    # Shows Window
    cmds.showWindow(window)


# Opens The Window From The Shelf, Skipped In Batch Mode i.e. mayapy & Render Farm
if not cmds.about(batch=True):
    superCleanUI()
