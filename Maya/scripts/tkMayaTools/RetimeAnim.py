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

from Toonkit_Core import tkLogger

import pymel.core as pc
import tkMayaCore as tkc

__author__ = "Cyril GIBAUD - Toonkit"

VERSIONINFO = "1.0.0.0"

class RetimeAnim(Tool):
    def __init__(self, inContext=None, inDebug=False):
        super(RetimeAnim, self).__init__(inName="Retime anim", inDescription="Retime animation with a time factor ('2' means 2 times faster/shorter), from a given reference frame.",
            inUsage="Select some transforms or animCurves and run", inVersion=VERSIONINFO, inContext=inContext, inDebug=inDebug, inOptions=None)

        self.options = Options(inPath=self.getOptionsPath())
        self.options.addOption("TimeFactor", 1.0, "Time factor ('2' means 2 times faster/shorter)", "Time factor")
        self.options.addOption("RefFrame", 1, "Reference frame", "Reference frame")
        self.options.addOption("Snap", True, "Snap to whole frames", "Snap")

        if not self.options.isSaved():
            self.saveOptions()

    def execute(self, *args, **kwargs):
        super(RetimeAnim, self).execute(*args, **kwargs)

        sel = pc.ls(sl=True)

        if len(sel) == 0:
            sel = pc.ls("::*", type=tkc.ANIMTYPES)

        if len(sel) > 0 and (sel[0].type() == "transform" or sel[0].type() in tkc.ANIMTYPES):
            for selItem in sel:
                keys = pc.keyframe(selItem, query=True, timeChange=True)

                #If we stretch time (self.arguments[0] < 1.0), take the keys in reverse order
                if self.arguments[0] < 1.0:
                    keys.reverse()

                for key in keys:
                    
                    newTime = (key - self.arguments[1]) * (1 / self.arguments[0]) + self.arguments[1]
                    if self.arguments[2]:
                        newTime = int(newTime)

                    tkLogger.debug("Move '{0}' from '{1}' to '{2}'".format(selItem, key, newTime))
                    pc.keyframe(selItem, time=(key,), absolute=True, timeChange=newTime)

        else:
            self.warning("Please select some transforms or animCurves !")