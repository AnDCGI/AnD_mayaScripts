#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# © 2026 AnD CGI This work is licensed under a Creative Commons
# Attribution-ShareAlike 4.0 International License.
"""
AnD Maya Common. Shared helpers for the AnD Maya scripts, the tools are small shelf scripts so the repository path,
the optional config file & the Maya path setup live here in one place.

Optional settings are read from ~/Documents/AnD_mayaScripts/config.json, environment variables with the AND_MAYA_
prefix i.e. AND_MAYA_SAVE_SCENE_ROOT override them.
"""

import json
import os
import sys
import tempfile
from pathlib import Path


# Checks If A Folder Is The AnD_mayaScripts Repository
def isRepoFolder(path):
    return (path / "prefs" / "shelf" / "shelf_AnDCGI.mel").is_file() and (path / "scripts").is_dir()


def getCandidateRoots():
    """
    This function lists the folders that might be the repository, in the order they are checked.

    :return: List of folders
    """
    candidates = []

    # Set By The Installer Or By The User
    envRoot = os.environ.get("AND_MAYA_REPO_ROOT")
    if envRoot:
        candidates.append(Path(envRoot).expanduser())

    # The Folders Above This File
    candidates.extend(Path(__file__).resolve().parents)

    # The Usual Places Inside Documents
    documents = Path.home() / "Documents"
    candidates.extend([documents / "GitHub" / "AnD_mayaScripts", documents / "AnD_mayaScripts"])

    # The Current Working Directory & The Folders Above It
    try:
        candidates.extend(Path.cwd().resolve().parents)
        candidates.append(Path.cwd().resolve())
    except OSError:
        pass

    return candidates


def getRepoRoot():
    for candidate in getCandidateRoots():
        if isRepoFolder(candidate):
            return candidate
    return Path(__file__).resolve().parent.parent


# Declaring The Repository Paths
REPO_ROOT = getRepoRoot()
SCRIPTS_ROOT = REPO_ROOT / "scripts"
PY_SCRIPTS_ROOT = SCRIPTS_ROOT / "py-scripts"
PREFS_ROOT = REPO_ROOT / "prefs"
ICONS_ROOT = REPO_ROOT / "icons"
SHELF_FILE = PREFS_ROOT / "shelf" / "shelf_AnDCGI.mel"


def getUserFolder():
    """
    This function gets a writable folder for tool settings & output, i.e. ~/Documents/AnD_mayaScripts.
    AND_MAYA_SCRIPTS_HOME can point it somewhere else.

    :return: Path of the folder, it's created if it doesn't exist
    """
    root = os.environ.get("AND_MAYA_SCRIPTS_HOME")
    if root:
        path = Path(root).expanduser()
    else:
        path = Path.home() / "Documents" / "AnD_mayaScripts"
    path.mkdir(parents=True, exist_ok=True)
    return path


def getConfigPath():
    return getUserFolder() / "config.json"


def loadConfig():
    """
    This function reads the optional config.json, a missing or broken file gives an empty config.

    :return: Dict of settings
    """
    path = getConfigPath()
    if not path.exists():
        return {}
    try:
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return {}


def getConfigValue(key, default=None):
    """
    This function gets one setting, the AND_MAYA_<KEY> environment variable wins over config.json.

    :param key: Gets the setting name i.e. save_scene_root
    :param default: Gets the value used when the setting isn't set
    :return: Value of the setting
    """
    envKey = "AND_MAYA_" + key.upper()
    if envKey in os.environ:
        return os.environ[envKey]
    return loadConfig().get(key, default)


def ensureDirectory(path):
    directory = Path(path).expanduser()
    directory.mkdir(parents=True, exist_ok=True)
    return directory


# Gets A File In The System Temp Folder, Shared By Every Maya Session
def getTempStateFile(name):
    return Path(tempfile.gettempdir()) / name


def addPyScriptPaths():
    """
    This function adds the scripts folder & every tool folder inside py-scripts to the Python path, so the shelf
    buttons can import the tools by name.
    """
    paths = [SCRIPTS_ROOT, PY_SCRIPTS_ROOT]
    if PY_SCRIPTS_ROOT.exists():
        paths.extend(path for path in PY_SCRIPTS_ROOT.iterdir() if path.is_dir())
    for path in paths:
        value = str(path)
        if value not in sys.path:
            sys.path.insert(0, value)


def addIconPath():
    """
    This function adds the repository icons folder to Maya's icon lookup path.
    """
    value = str(ICONS_ROOT)
    paths = [part for part in os.environ.get("XBMLANGPATH", "").split(os.pathsep) if part]
    if value not in paths:
        paths.insert(0, value)
        os.environ["XBMLANGPATH"] = os.pathsep.join(paths)
