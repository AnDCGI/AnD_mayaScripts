#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# © 2020 AnD CGI This work is licensed under a Creative Commons
# Attribution-ShareAlike 4.0 International License.

"""Delete Arnold AOV nodes after importing scene references."""

import maya.cmds as cmds


def importReferences():
    """
    This function imports every reference in the scene, nested references are imported as they come up.
    References that fail to import are skipped with a warning.

    :return: List of imported reference file paths
    """
    importedList = []
    failedList = []
    while True:
        # Only Top Level References Are Listed, Nested Ones Show Up After Their Parent Is Imported
        refFiles = [rFile for rFile in cmds.file(query=True, reference=True) or [] if rFile not in failedList]
        if not refFiles:
            break
        for rFile in refFiles:
            try:
                refNode = cmds.referenceQuery(rFile, referenceNode=True)
                # Unloaded References Has To Be Loaded Before Importing
                if not cmds.referenceQuery(refNode, isLoaded=True):
                    cmds.file(loadReference=refNode)
                cmds.file(rFile, importReference=True)
                importedList.append(rFile)
            except RuntimeError as error:
                failedList.append(rFile)
                cmds.warning("Could not import reference {}: {}".format(rFile, error))
    return importedList


def deleteAOV():
    """
    This function deletes every Arnold AOV node in the scene.
    AOVs inside references can't be deleted, run importReferences() first to include them.

    :return: List of deleted AOV nodes
    """
    removedList = []
    aovList = cmds.ls(type="aiAOV") or []
    for node in aovList:
        if cmds.referenceQuery(node, isNodeReferenced=True):
            cmds.warning("Skipped referenced AOV " + node)
            continue
        print(node + " has been removed")
        cmds.delete(node)
        removedList.append(node)
    return removedList


# Runs Only When Executed Directly, Super Clean Imports It As A Helper
if __name__ == '__main__':
    # Import references first because some AOV nodes can live inside them.
    importReferences()
    # Delete every Arnold AOV node that remains in the current scene.
    deleteAOV()
