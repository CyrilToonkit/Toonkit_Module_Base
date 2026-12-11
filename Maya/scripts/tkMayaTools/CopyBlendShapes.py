"""
------------------------- LICENCE INFORMATION -------------------------------
    This file is part of Toonkit Module Lite, Python Maya library and module.
    Author : Cyril GIBAUD - Toonkit
    Copyright (C) 2014-2017 Toonkit
    http://toonkit-studio.com/

    Toonkit Module Lite is free software: you can redistribute it and/or modify
    it under the terms of the GNU Lesser General Public License as published by
    the Free Software Foundation, either version 3 of the License, or
    (at your option) any later version.

    Toonkit Module Lite is distributed in the hope that it will be useful,
    but WITHOUT ANY WARRANTY; without even the implied warranty of
    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
    GNU Lesser General Public License for more details.

    You should have received a copy of the GNU Lesser General Public License
    along with Toonkit Module Lite.  If not, see <http://www.gnu.org/licenses/>
-------------------------------------------------------------------------------
"""
from Toonkit_Core.tkToolOptions.tkOptions import Options
from tkMayaTools.tkMayaTool import MayaTool as Tool

import maya.cmds as mc
import tkMayaCore as tkc

import tkBlendShapes as tkbs

__author__ = "Cyril GIBAUD - Toonkit"

VERSIONINFO = "1.1.0.0"

@tkc.argValidator(tkc.argDoctor(0, inTypes="transform.mesh", inLength=0, inUseSel=True), tkc.argDoctor(1, inTypes="transform.mesh", inUseSel=True))
def getSel(inTargets=None, inSource=None):
    return inTargets, inSource

class CopyBlendShapes(Tool):
    def __init__(self, inContext=None, inDebug=False):
        super(CopyBlendShapes, self).__init__(inName="Copy Blendshapes", inDescription="Copy blendShapes between meshes",
            inUsage="Select any number of meshes copy blendShapes to first, then the ref mesh with blendShapes", inVersion=VERSIONINFO, inContext=inContext, inDebug=inDebug, inOptions=None)

        self.options = Options(inPath=self.getOptionsPath())
        self.options.addOption("SurfaceAssociation", 0, "Transfer mode", "Surface Association", inValues=tkc.SurfaceAssociations.getValues())

        if not self.options.isSaved():
            self.saveOptions()

    def execute(self, *args, **kwargs):
        super(CopyBlendShapes, self).execute(*args, **kwargs)

        inTargets, inSource = getSel()

        for target in inTargets:
            tkbs.copyBlendShapes(inSource, target, *self.arguments)
