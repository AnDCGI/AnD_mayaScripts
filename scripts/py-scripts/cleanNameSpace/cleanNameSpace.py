#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# © 2021 AnD CGI This work is licensed under a Creative Commons
# Attribution-ShareAlike 4.0 International License.

import maya.cmds as cmds  # Importing The Main Maya Python Module

# Declareing The Default Name Spaces
defaults = ['UI', 'shared']


# Used As A Sort Key, This Will Sort Namespaces By How Many Children They Have.
def numChildren(nmSp):
    return nmSp.count(':')


def cleanNameSpace():
    """
    This function merges every name space, except the defaults, with the :(root) name space.
    Name spaces of loaded references are read only, those are skipped with a warning.

    :return: List of name spaces that has been merged
    """
    # Set To :(root) Name Space
    cmds.namespace(setNamespace=':')

    # Get The List Of All Name Spaces In The Scene Excuding Defaults
    nameSpaces = [
        nmSp for nmSp in cmds.namespaceInfo(listOnlyNamespaces=True, recurse=True) or []
        if nmSp not in defaults
    ]

    # Reverse The List, So Name Spaces With More Children Comes On First.
    nameSpaces.sort(key=numChildren,
                    reverse=True)  # Skip This Line If Need To Delete One By One

    # Looping Over All To Remove
    mergedList = []
    for name in nameSpaces:
        try:
            cmds.namespace(removeNamespace=name,
                           mergeNamespaceWithRoot=True,
                           force=True)  # Name Spaces Must Be Empty For Removal
        except RuntimeError as error:
            # Referenced Name Spaces Can't Be Merged Until The Reference Is Imported
            cmds.warning("Could not merge {}: {}".format(name, error))
            continue
        print(name)
        mergedList.append(name)
    return mergedList


# Runs Only When Executed Directly, Super Clean Imports It As A Helper
if __name__ == '__main__':
    cleanNameSpace()
