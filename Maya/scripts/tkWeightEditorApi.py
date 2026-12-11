import re
import os

import maya.cmds as mc
import maya.mel as mel

from mWeightEditor.weightTools.abstractData import DataQuickSet
from mWeightEditor.weightTools.skinData import DataOfSkin

import locationModule
from Toonkit_Core import tkLogger

"""
TODO :
-UndoPlug ?
-Add reassign interpolation ?
"""

def loadUndoPlugin():
    oscarmodulepath = locationModule.OscarModuleLocation()

    plugPth = os.path.join(oscarmodulepath, "mWeightEditor", "weightTools", "undoPlug.py")
    mc.loadPlugin(plugPth)

def setLocks(inSkinData, inLockInfo):
    allColumnIndices = list(range(len(inSkinData.driverNames)))

    unlockedColumnIndices = []
    lockedColumnIndices = []

    for i in allColumnIndices:
        if inSkinData.lockedColumns[i] != inLockInfo[i]:
            (lockedColumnIndices if inLockInfo[i] else unlockedColumnIndices).append(i)

    if len(unlockedColumnIndices) > 0:
        inSkinData.unLockColumns(unlockedColumnIndices)

    if len(lockedColumnIndices) > 0:
        inSkinData.lockColumns(lockedColumnIndices)

class JointLocks(object):
    """Simple context that set the joint locks and restore them at exit"""
    def __init__(self, inSkinData, inUnlockedJoints=None, inKeepLocks=False):
        super().__init__()

        self.skinData = inSkinData
        self.unlockedJoints = inUnlockedJoints
        self.keepLocks = inKeepLocks

        self.oldLocks = []

    def __enter__(self):
        if self.keepLocks:
            return

        self.oldLocks = self.skinData.lockedColumns[:]

        allColumnIndices = list(range(len(self.skinData.driverNames)))

        if self.unlockedJoints is None:
            #Unlock all
            setLocks(self.skinData, [False] * len(allColumnIndices))
            return

        newLocks = [True] * len(allColumnIndices)
        for jointName in self.unlockedJoints:
            if not jointName in self.skinData.driverNames:
                continue
            newLocks[self.skinData.driverNames.index(jointName)] = False

        setLocks(self.skinData, newLocks)

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.keepLocks:
            return
        
        setLocks(self.skinData, self.oldLocks)

def getSkinData(inObject=None):
    oldSel = mc.ls(sl=True)
    
    manageSelection = not inObject is None and (len(oldSel) == 0 or oldSel[0] != inObject)
    
    skinData = DataOfSkin(
            useShortestNames=True,
            hideZeroColumn=True,
            mainWindow=None,
            createDisplayLocator=False,
        )
    
    if manageSelection:
        mc.select(inObject)
    
    skinData.getAllData(
            displayLocator=True,
            getskinWeights=True,
            force=True,
            inputVertices=None)
            
    if manageSelection:
        mc.select(oldSel)
    
    return skinData

def getFakeChunksAndColumns(inSkinData, inJoints):
    chunks = []
    columnIds = []
    
    for joint in inJoints:
        columnIndex = inSkinData.driverNames.index(joint)
        
        chunks.append( (inSkinData.vertices[0], inSkinData.vertices[-1], columnIndex, columnIndex) )
        columnIds.append(columnIndex)

    return chunks, columnIds

def getSkinCluster(inObject):
    skins = mc.ls(mc.listHistory(inObject, levels=3), type="skinCluster")
    
    for skin in skins:
        geo = mc.skinCluster(skin, q=True, geometry=True)[0]
        if geo == inObject or mc.listRelatives(geo, parent=True)[0] == inObject:
            return skin

    skins = mc.ls(mc.listHistory(inObject), type="skinCluster")

    for skin in skins:
        geo =  mc.skinCluster(skin, q=True, geometry=True)[0]
        if geo == inObject or mc.listRelatives(geo, parent=True)[0] == inObject:
            return skin

    return None

def postSetValue(inSkinData):
    if not mc.pluginInfo("undoPlug", query=True, loaded=True):
        loadUndoPlugin()

    if isinstance(inSkinData, DataOfSkin):
        inSkinData.postSkinSet()
        undoArgs = (inSkinData.undoValues,)
        redoArgs = (inSkinData.redoValues,)
        #inSkinData.undoDic["mainWindow"] = self

        newClass = DataQuickSet(undoArgs, redoArgs, **inSkinData.undoDic)
        mc.pythonCommand(hex(id(newClass)))

    else:
        undoArgs = (inSkinData.undoValues,)
        redoArgs = (inSkinData.redoValues,)
        newClass = DataQuickSet(undoArgs, redoArgs, mainWindow=None)
        mc.pythonCommand(hex(id(newClass)))

def smooth(inObj, inSmooth=2, inUnlockedJoints=None, inSkinData=None):
    if not mc.pluginInfo("blurSkin", query=True, loaded=True):
            mc.loadPlugin("blurSkin")

    inSkinData = inSkinData or getSkinData(inObj)

    inSkinData.getConnectedBlurskinDisplay(disconnectWeightList=True)

    chunks = [ (0, inSkinData.rowCount - 1, 0, inSkinData.columnCount - 1) ]
    if not inUnlockedJoints is None:
        #Lock all but "inJoints"
        with JointLocks(inSkinData, inUnlockedJoints=inUnlockedJoints, inKeepLocks=False):
            inSkinData.smoothSkin(chunks, repeat=inSmooth)
    else:
        inSkinData.smoothSkin(chunks, repeat=inSmooth)
        
    if inSkinData.blurSkinNode and mc.objExists(inSkinData.blurSkinNode):
            mc.delete(inSkinData.blurSkinNode)

def reassignLocally(inObj, inJoints, inUnlockedJoints=None, inKeepLocks=False, inOldData=None, inSmooth=0):
    #First of all add eventually missing joints
    skinCluster = getSkinCluster(inObj)
    if skinCluster is None:
        mc.warning("No skinCluster found on " + inObj)
        return inOldData

    actualJoints = mc.skinCluster(skinCluster, q=True, influence=True)
    
    missingJoints = list(set(inJoints) - set(actualJoints))
    
    if len(missingJoints) > 0:
        mc.skinCluster(skinCluster, e=True, lw=True, wt=0, ai=missingJoints)
        inOldData = None
        
    skinData = inOldData or getSkinData(inObj)
    chunks, actualyVisibleColumns = getFakeChunksAndColumns(skinData, inJoints)
    
    #Make sure reassigned joints are in unlockedJoints
    if not inUnlockedJoints is None: 
        inUnlockedJoints = list(set(inUnlockedJoints).union(set(inJoints)))

    #Manage locking
    with JointLocks(skinData, inUnlockedJoints=inUnlockedJoints, inKeepLocks=inKeepLocks):
        skinData.preSettingValuesFn(chunks, actualyVisibleColumns)
        if len(inJoints) > 1:
            skinData.reassignLocally()
        else:
            skinData.absoluteVal(1.0)
        postSetValue(skinData)

    if inSmooth > 0:
        smooth(inObj, inSmooth, inUnlockedJoints, skinData)

    return skinData

def setValue(inObj, inJoints, value, inUnlockedJoints=None, inKeepLocks=False, inOldData=None):
    #First of all add eventually missing joints
    skinCluster = getSkinCluster(inObj)
    if skinCluster is None:
        mc.warning("No skinCluster found on " + inObj)
        return inOldData

    actualJoints = mc.skinCluster(skinCluster, q=True, influence=True)
    
    missingJoints = list(set(inJoints) - set(actualJoints))
    
    if len(missingJoints) > 0:
        mc.skinCluster(skinCluster, e=True, lw=True, wt=0, ai=missingJoints)
        inOldData = None
        
    skinData = inOldData or getSkinData(inObj)
    chunks, actualyVisibleColumns = getFakeChunksAndColumns(skinData, inJoints)

    #Make sure reassigned joints are in unlockedJoints
    if not inUnlockedJoints is None: 
        inUnlockedJoints = list(set(inUnlockedJoints).union(set(inJoints)))

    #Manage locking
    with JointLocks(skinData, inUnlockedJoints=inUnlockedJoints, inKeepLocks=inKeepLocks):
        skinData.preSettingValuesFn(chunks, actualyVisibleColumns)
        skinData.absoluteVal(value)
        postSetValue(skinData)

TWISTS = {

    "Spine":[
        ["Spine_Twist_1_Deform","Spine_Twist_2_Deform","Spine_Twist_3_Deform","Spine_Twist_4_Deform","Spine_Twist_5_Deform"],
        ["Spine_Part2_Deform"]
    ],

    "Neck":[
        ["Neck_Twist_2_Deform","Neck_Twist_3_Deform","Neck_Twist_4_Deform"],
        ["Neck_Middle_Deform"]
    ],

    "Left_Arm_Up":[
        ["Left_Arm_Twist_Up_1_Deform","Left_Arm_Twist_Up_2_Deform","Left_Arm_Twist_Up_3_Deform","Left_Arm_Twist_Up_4_Deform","Left_Arm_Twist_Up_5_Deform"],
        ["Left_Arm_Twist_Up_Start_Deform", "Left_Arm_Twist_Up_End_Deform"]
    ],
    "Left_Arm_Dwn":[
        ["Left_Arm_Twist_Dwn_1_Deform","Left_Arm_Twist_Dwn_2_Deform","Left_Arm_Twist_Dwn_3_Deform","Left_Arm_Twist_Dwn_4_Deform","Left_Arm_Twist_Dwn_5_Deform"],
        ["Left_Arm_Twist_Dwn_Start_Deform", "Left_Arm_Twist_Dwn_End_Deform"]
    ],

    "Left_Leg_Up":[
        ["Left_Leg_Twist_Up_1_Deform","Left_Leg_Twist_Up_2_Deform","Left_Leg_Twist_Up_3_Deform","Left_Leg_Twist_Up_4_Deform","Left_Leg_Twist_Up_5_Deform"],
        ["Left_Leg_Twist_Up_Start_Deform", "Left_Leg_Twist_Up_End_Deform"]
    ],
    "Left_Leg_Dwn":[
        ["Left_Leg_Twist_Dwn_1_Deform","Left_Leg_Twist_Dwn_2_Deform","Left_Leg_Twist_Dwn_3_Deform","Left_Leg_Twist_Dwn_4_Deform","Left_Leg_Twist_Dwn_5_Deform"],
        ["Left_Leg_Twist_Dwn_Start_Deform", "Left_Leg_Twist_Dwn_End_Deform"]
    ],

    "Right_Arm_Up":[
        ["Right_Arm_Twist_Up_1_Deform","Right_Arm_Twist_Up_2_Deform","Right_Arm_Twist_Up_3_Deform","Right_Arm_Twist_Up_4_Deform","Right_Arm_Twist_Up_5_Deform"],
        ["Right_Arm_Twist_Up_Start_Deform", "Right_Arm_Twist_Up_End_Deform"]
    ],
    "Right_Arm_Dwn":[
        ["Right_Arm_Twist_Dwn_1_Deform","Right_Arm_Twist_Dwn_2_Deform","Right_Arm_Twist_Dwn_3_Deform","Right_Arm_Twist_Dwn_4_Deform","Right_Arm_Twist_Dwn_5_Deform"],
        ["Right_Arm_Twist_Dwn_Start_Deform", "Right_Arm_Twist_Dwn_End_Deform"]
    ],

    "Right_Leg_Up":[
        ["Right_Leg_Twist_Up_1_Deform","Right_Leg_Twist_Up_2_Deform","Right_Leg_Twist_Up_3_Deform","Right_Leg_Twist_Up_4_Deform","Right_Leg_Twist_Up_5_Deform"],
        ["Right_Leg_Twist_Up_Start_Deform", "Right_Leg_Twist_Up_End_Deform"]
    ],
    "Right_Leg_Dwn":[
        ["Right_Leg_Twist_Dwn_1_Deform","Right_Leg_Twist_Dwn_2_Deform","Right_Leg_Twist_Dwn_3_Deform","Right_Leg_Twist_Dwn_4_Deform","Right_Leg_Twist_Dwn_5_Deform"],
        ["Right_Leg_Twist_Dwn_Start_Deform", "Right_Leg_Twist_Dwn_End_Deform"]
    ],

}

WILCARD_RE = re.compile(r"(?<=[^.+?}])\*")
def reassignMultiple(inObjects=None, inPresets=TWISTS, inFilters=["*"], inReverse=False, inSmooth=0):
    """_summary_

    Args:
        inObjects (_type_, optional): _description_. Defaults to None.
        inPresets (_type_, optional): _description_. Defaults to TWISTS.
        inFilters (list, optional): _description_. Defaults to ["*"].
        inReverse (bool, optional): _description_. Defaults to False.
        inSmooth (int, optional): _description_. Defaults to 0.

    reassignMultiple(inFilters=None, inReverse=False, inSmooth=2)
    """

    inObjects = inObjects or mc.ls(sl=True)

    assert len(inObjects) > 0, "No objects given !"

    #Manage filters
    matchingPresets = {}
    if inFilters in [ None, [], "*", ".*", ["*"], [".*"] ]:
        matchingPresets = inPresets
    else:
        if isinstance(inFilters, str):
            inFilters = [inFilters]

        for key, values in inPresets.items():
            for inFilter in inFilters:
                inFilter = WILCARD_RE.sub(".*", inFilter)
                if re.match(inFilter, key):
                    matchingPresets[key] = values
                    break

    gMainProgressBar = mel.eval('$tmp = $gMainProgressBar')

    mc.progressBar( gMainProgressBar,
    edit=True,
    beginProgress=True,
    isInterruptable=True,
    status="Reassign Multiple",
    maxValue=len(inObjects) * len(matchingPresets))

    
    for obj in inObjects:
        skinData = None

        ns = ":".join(obj.split(":")[0:-1])
        if len(ns) > 0:
            ns += ":"

        for key, values in matchingPresets.items():
            joints, unlockJoints = values

            actualJoints = [ns+j for j in (unlockJoints if inReverse else joints)]
            if not unlockJoints is None:
                actualUnlockJoints = [ns+j for j in (joints if inReverse else unlockJoints)]

            message = "Reassign {0} on {1}".format(key, obj)
            tkLogger.info(message)
            mc.progressBar(gMainProgressBar, edit=True, step=1, status=message)
            skinData = reassignLocally(obj, actualJoints, inUnlockedJoints=actualUnlockJoints, inOldData=skinData, inSmooth=inSmooth)

    mc.progressBar(gMainProgressBar, edit=True, endProgress=True)