#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# © 2020 AnD CGI This work is licensed under a Creative Commons
# Attribution-ShareAlike 4.0 International License.
"""
Clean Unknown Plugins. This script will delete any unknown plugins from Maya Scene. The list of deleted plugins can
be seen on Maya Script Editor
"""
import maya.cmds as cmds  # Importing The Main Maya Python Module

"""
When a pre-Maya 6.5 file that contains references is converted to a later version Maya file, a reference node named
"_UNKNOWN_REF_NODE_" may be created and/or a special "_UNKNOWN_REF_NODE_" entry may be added to existing reference
nodes. This node type was used to store any edits that were made prior to 6.5 until those edits could be applied. Once
all references in the scene have been loaded, all edits should be applied and the _UNKNOWN_REF_NODE_ areas and nodes
should disappear. If there are any edits which can not be applied (for example, nodes in the original reference file
that were renamed or deleted), the _UNKNOWN_REF_NODE_ will remain in the file.

If you need to remove these reference nodes, you can do so by querying for the _UNKNOWN_REF_NODE_ and deleting it.
That is, this specific node type cannot be deleted using the Reference Editor. In the Script Editor:

delete “_UNKNOWN_REF_NODE_”
"""


def cleanUnknownPlugins():
    """
    This function deletes unknown nodes, removes unknown plugins & the "_UNKNOWN_REF_NODE_" if it's there.
    Nodes that can't be deleted (locked or referenced) are skipped with a warning.

    :return: List of deleted nodes & removed plugins
    """
    removedList = []

    # Deleting Unknown Nodes One By One, So One Locked Node Doesn't Stop The Rest
    for node in cmds.ls(type="unknown") or []:
        try:
            cmds.delete(node)
        except (RuntimeError, ValueError) as error:
            cmds.warning("Could not delete {}: {}".format(node, error))
            continue
        print(node)
        removedList.append(node)

    # Removing Unknown Plugins
    plg_ls = cmds.unknownPlugin(q=True, l=True)
    if plg_ls:
        for plugin in plg_ls:
            print(plugin)
            cmds.unknownPlugin(plugin, r=True)
            removedList.append(plugin)

    # Deletes "_UNKNOWN_REF_NODE_" Only If It's There
    if '_UNKNOWN_REF_NODE_' in (cmds.ls(type='reference') or []):
        cmds.delete("_UNKNOWN_REF_NODE_")
        removedList.append("_UNKNOWN_REF_NODE_")

    return removedList


# Runs Only When Executed Directly, Super Clean Imports It As A Helper
if __name__ == '__main__':
    cleanUnknownPlugins()
