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
import re
import os
import six
basestring = six.string_types
import fnmatch
from collections.abc import Iterable
import time

import maya.cmds as mc
import maya.mel as mel
import pymel.core as pc
from TkApi import maya_api as tkApi
import tkMayaCore as tkc
import tkMath
import tkRig
import tkOutfits
import tkNodeling as tkn
import tkWeightEditorApi as wapi

from Toonkit_Core import tkLogger, tkCore as tc

__author__ = "Cyril GIBAUD - Toonkit"

"""
#Copy Point positions on two selected objects, ref first, then target
import tkBlendShapes
reload(tkBlendShapes)

tkBlendShapes.matchPointPositions(pc.selected()[0], pc.selected()[1])
"""

MESH_REF_NAME = "tkBs_{0}_refMesh"

POSE_GRP_NAME = "tkBs_{0}_grp"

EDIT_MESH_NAME = "tkBs_{0}_pose_{1}_editMesh"

DELTA_MESH_NAME = "tkBs_{0}_pose_{1}_corrective"

WEIGHT_REG = re.compile("weight\\[([0-9]+)\\]")

TARGETITEM_REG = re.compile(".*\.inputTargetItem\[([0-9]+)\]$")

def getBsNode(inObj):
    bsOps = mc.ls(mc.listHistory(inObj, gl=True, pdo=True, lf=True, f=False, il=2), type="blendShape")
    if len(bsOps) > 0:
        return bsOps[0]

    return None

def getBSTargetFromIndex(inBlendShape, inIndex, inAtValue=1.0):
    aliases = mc.aliasAttr(inBlendShape, query=True)

    if aliases is None:
        return None

    for i in range(int(len(aliases)/2)):
        alias = [aliases[2*i], aliases[2*i+1]]
        if alias[1] == "weight[{0}]".format(inIndex):
            return alias[0]

    return None

def getBSIndexFromTarget(inBlendShape, inTarget):
    aliases = mc.aliasAttr(inBlendShape, query=True)

    for i in range(int(len(aliases)/2)):
        alias = [aliases[2*i], aliases[2*i+1]]
        if alias[0] == inTarget:
            matchObj = WEIGHT_REG.match(alias[1])
            if matchObj:
                return int(matchObj.groups(0)[0])

    return None

def getBSTargets(inBlendShape, asIndices=False, includeInBetweens=False):
    arrayAttrs = [target for target in mc.listAttr("{0}.weight".format(inBlendShape), multi=True) if not WEIGHT_REG.match(target)]

    if includeInBetweens:
        completeArrayAttrs = []

        for arrayAttr in arrayAttrs:
            completeArrayAttrs.append((arrayAttr, 1.0))

            attrs = mc.listAttr(inBlendShape +".inputTarget[0].inputTargetGroup[{0}].inputTargetItem".format(getBSIndexFromTarget(inBlendShape, arrayAttr)), multi=True)
            for attr in attrs:
                matchObj = TARGETITEM_REG.match(attr)
                if matchObj and matchObj.groups(0)[0] != "6000":#this would be the value at 1.0, already added
                    completeArrayAttrs.append((arrayAttr, bSItemIndexToTargetValue(int(matchObj.groups(0)[0]))))

        if asIndices:
            return [(getBSIndexFromTarget(inBlendShape, target), atValue) for target, atValue in completeArrayAttrs]

        return completeArrayAttrs

    if asIndices:
        return [getBSIndexFromTarget(inBlendShape, target) for target in arrayAttrs]

    return arrayAttrs

def getFirstAvailableIndex(inBlendShape):
    #return mel.eval("bsMultiIndexForTarget "+inBlendShape+" "+str(mc.blendShape(inBlendShape, query=True,wc=True)-1)) + 1
    return mc.blendShape(inBlendShape, query=True,wc=True)

def getSource(inBlendShape):
    sourceMeshes = mc.ls(mc.listHistory(inBlendShape, gl=True, lf=True, f=True, il=2), type="mesh")

    if len(sourceMeshes) == 0:
        tkLogger.warning("source Mesh can't be found !")
        return None
    return sourceMeshes[0]

def cleanUpBlendShapeWeights(inBlendShape):
    arrayAttrs = mc.listAttr("{0}.weight".format(inBlendShape), multi=True)
   
    for target in arrayAttrs:
        if re.search("weight\\[.*\\]", target):
            mc.removeMultiInstance(inBlendShape+"."+target)

@tc.deprecated("Old shapes toolkit, use ShapeVectors API instead")
def editTarget(inBlendShape, inTarget, corrective=None):
    if isinstance(inTarget, basestring):
        inTarget = getBSIndexFromTarget(inBlendShape, inTarget)
        if inTarget == None:
            tkLogger.warning("Can't get index from target {0}".format(inTarget))

    arrayAttrs = mc.listAttr("{0}.weight".format(inBlendShape), multi=True)

    """
    if len(arrayAttrs) <= inTarget:
        mc.warning("Target index wasn't found !")
        return None
    """

    targetMeshes = mc.ls(mc.listConnections("{0}.inputTarget[0].inputTargetGroup[{1}].inputTargetItem[6000].inputGeomTarget".format(inBlendShape, inTarget), shapes=True), type="mesh")
    if targetMeshes != None and len(targetMeshes) > 0:
        tkLogger.warning("Target mesh already connected : {0}".format(targetMeshes[0]))
        return targetMeshes[0]

    vectors =  mc.getAttr("{0}.inputTarget[0].inputTargetGroup[{1}].inputTargetItem[6000].inputPointsTarget".format(inBlendShape, inTarget))

    if vectors == None or len(vectors) == 0:
        tkLogger.warning("Target index is empty !")
        return None

    components = mc.getAttr("{0}.inputTarget[0].inputTargetGroup[{1}].inputTargetItem[6000].inputComponentsTarget".format(inBlendShape, inTarget))

    if components == None or len(components) == 0:
        tkLogger.warning("Target components does not match !")
        return None

    sourceMeshes = mc.ls(mc.listHistory(inBlendShape, gl=True, lf=True, f=True, il=2), type="mesh")

    if len(sourceMeshes) == 0:
        tkLogger.warning("source Mesh can't be found !")
        return None
    sourceMesh = sourceMeshes[0]

    targetName = getBSTargetFromIndex(inBlendShape, inTarget)
    dupe = pc.PyNode(duplicateAndClean(sourceMesh, inTargetName=targetName, inMuteDeformers=True))
    dupeShape = dupe.getShapes()[0]

    targetPoints = dupeShape.getPoints()
    reg = re.compile("vtx\\[([0-9]+)\\]")
    regRange = re.compile("vtx\\[([0-9]+:[0-9]+)\\]")

    curVector = 0
    for i in range(len(components)):
        component = components[i]
        matchObj = reg.match(component)
        if matchObj:
            vtx = int(matchObj.groups(0)[0])
            targetPoints[vtx] = targetPoints[vtx] + vectors[curVector]
            curVector += 1
        else:
            matchObj = regRange.match(component)
            if matchObj:
                vtxBefore, vtxAfter = [int(a) for a in matchObj.groups(0)[0].split(":")]
                for j in range(vtxBefore, vtxAfter+1):
                    targetPoints[j] = targetPoints[j] + vectors[curVector]
                    curVector += 1

    dupeShape.setPoints(targetPoints)

    mc.connectAttr("{0}.worldMesh[0]".format(dupeShape.name()), "{0}.inputTarget[0].inputTargetGroup[{1}].inputTargetItem[6000].inputGeomTarget".format(inBlendShape, inTarget), force=True)
    
    return dupe

@tc.deprecated("Old shapes toolkit, use ShapeVectors API instead")
def editTargets(inBlendShape):
    targets = []

    arrayAttrs = pc.listAttr("{0}.weight".format(inBlendShape), multi=True)

    for arrayAttr in arrayAttrs:
        target = editTarget(inBlendShape, arrayAttr, corrective=None)
        if target != None:
            targets.append(target)

    return targets

@tc.deprecated("Old shapes toolkit, use ShapeVectors API instead")
def rebuildAllTargets(inObject, inProgress=True):
    inObject = tkc.getNode(inObject)

    bss = []
    targets = []

    if inObject.type() == "blendShape":
        bss = [inObject]
    else:
        bss = pc.listHistory(inObject, type="blendShape")

    for bs in bss:
        targetCount = pc.blendShape(bs, wc=True, q=True)

        gMainProgressBar = pc.mel.eval('$tmp = $gMainProgressBar')
        if inProgress:
            pc.progressBar( gMainProgressBar,
                edit=True,
                beginProgress=True,
                isInterruptable=True,
                status="Rebuilding shape targets",
                maxValue=targetCount )

        for i in range(targetCount):
            targets.extend(pc.sculptTarget(bs, e=True, regenerate=True, target=i))
            if inProgress:
                pc.progressBar(gMainProgressBar, edit=True, step=1)
            
        if inProgress:
            pc.progressBar(gMainProgressBar, edit=True, endProgress=True)

    return targets

def duplicateAndClean(inSourceMesh, inTargetName="$REF_dupe", inMuteDeformers=True, inMaterials=False, inParentOnly=False):
    #Make sure every deformer is at 0 before duplication
    envelopes = {}
    if inMuteDeformers:
        envelopes = muteDeformers(inSourceMesh)
    
    dupe = mc.duplicate(inSourceMesh, rr=True, parentOnly=inParentOnly)[0]

    if '$REF' in inTargetName:
        inTargetName = inTargetName.replace('$REF', inSourceMesh)

    dupe = mc.rename(dupe, inTargetName)
    
    shapes = mc.listRelatives(dupe, shapes=True, fullPath=True)
    if shapes != None:
        for shape in shapes:
            if mc.getAttr("{0}.intermediateObject".format(shape)):
                mc.delete(shape)
            else:
                mc.setAttr("{0}.overrideDisplayType".format(shape), 0)

    if inMuteDeformers:
        restoreDeformers(inSourceMesh, envelopes)

    if inMaterials:
        tkOutfits.assignShader(pc.PyNode("lambert1"), pc.PyNode(dupe))

    return dupe

"""
Create deformation layers based on the final (end of chain) mesh or surface
"""
@tkc.argValidator(tkc.argDoctor(0, inTypes=["transform.mesh", "transform.nurbsSurface"], inUseSel=True))
def makeGeoLayers(inGeo=None, inLayers=2, inSuffix="_layer{0:02d}"):
    layers = []
    
    mc.reorder(inGeo, back=True)
    #Create layers
    for i in range(1, inLayers+1):
        layerName = inGeo + inSuffix.format(i)
        #TODO check if a layer already exists
        layers.append(duplicateAndClean(inGeo, layerName))
    layers.append(inGeo)
    
    #Connect layers
    for source, dest in zip(layers, layers[1:]):
        #TODO check if a connection already exists
        bs = mc.blendShape( source, dest, name=source + "_BS")
        mc.blendShape(bs, edit=True, w=[(0, 1)] )

@tkc.argValidator(tkc.argDoctor(0, inTypes=["transform.mesh", "transform.nurbsSurface"], inLength=0, inUseSel=True))
def makeGeosLayers(inGeos=None, inLayers=2, inSuffix="_layer{0:02d}"):
    for geo in inGeos:
        makeGeoLayers(inGeo=geo, inLayers=inLayers, inSuffix=inSuffix)

def _matchPointPositions(inRef, inTarget, inMap=None, inRefPoints=None, inTargetPoints=None, inWorldSpace=False):
    inRef = tkc.getNode(inRef)
    inTarget = tkc.getNode(inTarget)
    
    refShape = None

    VALIDTYPES = ["mesh", "nurbsSurface"]
    refType = None
    targetType = None

    if inRef.type() in VALIDTYPES:
        refType = inRef.type()
        refShape = inRef
    else:
        refShapes = inRef.getShapes(noIntermediate=True)
        for shape in refShapes:
            if shape.type() in VALIDTYPES:
                refType = shape.type()
                refShape = shape
                break
                
        if refShape is None:
            tkLogger.warning(inRef.name() + " is not a valid (must be of type {0}) !!".format(VALIDTYPES))
            return False

    targetShape = None

    if inTarget.type() in VALIDTYPES:
        targetType = inTarget.type()
        targetShape = inTarget
    else:
        targetShapes = inTarget.getShapes(noIntermediate=True)
        for shape in targetShapes:
            if shape.type() in VALIDTYPES:
                targetType = shape.type()
                targetShape = shape
                break
                
        if targetShape is None:
            tkLogger.warning(inTarget.name() + " is not a valid (must be of type {0}) !!".format(VALIDTYPES))
            return False
    refPoints = inRefPoints or tkApi.getPointPositions(inRef.name(), worldSpace=inWorldSpace) if refType == "mesh" else refShape.getCVs()
    targetPoints = inTargetPoints or tkApi.getPointPositions(inTarget.name(), worldSpace=inWorldSpace) if targetType == "mesh" else targetShape.getCVs()

    for i in range(len(refPoints)):
        if i >= len(targetPoints):
            break

        if inMap is None or i >= len(inMap):
            targetPoints[i] = refPoints[i]
        elif inMap[i] >= 0.9999:
            targetPoints[i] = refPoints[i]
        elif inMap[i] >= 0.0001:
            targetPoints[i][0] = (1 - inMap[i]) * targetPoints[i][0] + inMap[i] * refPoints[i][0]
            targetPoints[i][1] = (1 - inMap[i]) * targetPoints[i][1] + inMap[i] * refPoints[i][1]
            targetPoints[i][2] = (1 - inMap[i]) * targetPoints[i][2] + inMap[i] * refPoints[i][2]

    if targetType == "mesh":
        tkc.POINT_POSITIONS = targetPoints
        pc.setPointPositions(inTarget.name(), worldSpace=inWorldSpace)
        tkc.POINT_POSITIONS = None
    else:
        targetShape.setCVs(targetPoints, space='world' if inWorldSpace else 'preTransform')
        targetShape.updateSurface()

    return True

def matchPointPositions(inRef, inTarget, sided=False, rightToLeft=False, treshold=2.0, offset=0.0, interp=tkMath.INTERPOLATION.COSINE, inWorldSpace=False):
    if not sided:
        return _matchPointPositions(inRef, inTarget, inWorldSpace=inWorldSpace)

    inRef = tkc.getNode(inRef)
    inTarget = tkc.getNode(inTarget)

    refShape = None

    if inRef.type() == "mesh":
        refShape = inRef
    else:
        refShapes = inRef.getShapes(noIntermediate=True)
        for shape in refShapes:
            if shape.type() == "mesh":
                refShape = shape
                break
                
        if refShape is None:
            tkLogger.warning(inRef.name() + " is not a mesh !!")
            return False

    targetShape = None

    if inTarget.type() == "mesh":
        targetShape = inTarget
    else:
        targetShapes = inTarget.getShapes(noIntermediate=True)
        for shape in targetShapes:
            if shape.type() == "mesh":
                targetShape = shape
                break
                
        if targetShape is None:
            tkLogger.warning(inTarget.name() + " is not a mesh !!")
            return False

    refPoints = refShape.getPoints()
    targetPoints = targetShape.getPoints()

    weightMap = []

    for i in range(len(refPoints)):
        if i >= len(targetPoints):
            break

        xValue = refPoints[i][0] - offset
        if rightToLeft:
            if xValue < -treshold:
                weightMap.append(1.0)

            elif xValue < treshold:#in treshold
                factor = 1 - ((xValue + treshold) / (2 * treshold))

                if interp != tkMath.INTERPOLATION.LINEAR:
                    factor = tkMath.interpolate(factor, inInterp=interp)

                weightMap.append(factor)

            else:
                weightMap.append(0.0)
        else:
            if xValue > treshold:
                weightMap.append(1.0)
            elif xValue > -treshold:#in treshold
                factor = (xValue + treshold) / (2 * treshold)

                if interp != tkMath.INTERPOLATION.LINEAR:
                    factor = tkMath.interpolate(factor, inInterp=interp)

                weightMap.append(factor)

            else:
                weightMap.append(0.0)

    _matchPointPositions(refShape, targetShape, weightMap, refPoints, targetPoints, inWorldSpace=inWorldSpace)

def matchPointPositionsFromInfluences(inRef, inTarget, inInfluences, inSkinGeometry=None):
    if not isinstance(inInfluences, (list, tuple)):
        inInfluences = (inInfluences,)

    inRef = tkc.getNode(inRef)
    inTarget = tkc.getNode(inTarget)
    inInfluences = tkc.getNodes(inInfluences)
    inSkinGeometry = tkc.getNode(inSkinGeometry)

    skins = pc.listHistory(inInfluences[0], future=True, type="skinCluster")

    assert len(skins) > 0,"No skinning connected to given influences ({0})".format(inInfluences)

    if inSkinGeometry is None:
        inSkinGeometry = inTarget

        shape = inSkinGeometry.getShape()

        skinMatches = False
        for skin in skins:
            geos = skin.getGeometry()
            if shape in geos:
                skinMatches = True
                break

        if not skinMatches:
            inSkinGeometry = inRef

            shape = inSkinGeometry.getShape()
            skinMatches = False
            for skin in skins:
                geos = skin.getGeometry()
                if shape in geos:
                    skinMatches = True
                    break
 
        if not skinMatches:
            inSkinGeometry = skins[0].getGeometry()[0].getParent()

    weightMap = []

    for influence in inInfluences:
        weights = tkc.getWeights(inSkinGeometry, influence)
        i = 0
        for weight in weights:
            if len(weightMap) <= i:
                weightMap.append(weight / 100.0)
            else:
                weightMap[i] += weight / 100.0
            i += 1

    _matchPointPositions(inRef, inTarget, weightMap)

def cutBsFromInfluences(inRef, inTarget, inInfluences, inSkinGeometry=None):
    inRef = tkc.getNode(inRef)
    inTarget = tkc.getNode(inTarget)
    inInfluences = tkc.getNodes(inInfluences)
    inSkinGeometry = tkc.getNode(inSkinGeometry)

    results = []

    #Use specific "ref" geometry instead of the given one if it exists
    refShortName = inRef.stripNamespace().split("__")[0]
    if not inSkinGeometry is None and not inSkinGeometry.name().startswith(refShortName):
        
        inSkinGeometry = tkc.getNode(refShortName + "_" + inSkinGeometry.name()) or inSkinGeometry
        tkLogger.debug("Cut From Infs | Spec geo: {} {}".format(refShortName + "_" + inSkinGeometry.name(), inSkinGeometry))

    if inSkinGeometry is None:
        if not tkc.getSkinCluster(inTarget) is None:
            inSkinGeometry = inTarget
        elif not tkc.getSkinCluster(inRef) is None:    
            inSkinGeometry = inRef

    for influence in inInfluences:
        infMesh = duplicateAndClean(inTarget.name(), "{0}_{1}".format(inRef.name(), str(influence.stripNamespace())))
        node = pc.PyNode(infMesh)
        results.append(node)
        tkLogger.debug("Cut From Infs | FromInf : {} {} {} {}".format(inRef, node, influence, inSkinGeometry))

        matchPointPositionsFromInfluences(inRef, node, influence, inSkinGeometry=inSkinGeometry)

    return results

#cutLeftRight(pc.selected()[0], pc.selected()[1], 2.0)
def cutLeftRight(inRef, inTarget, treshold=2.0, interp=tkMath.INTERPOLATION.COSINE):
    inRef = tkc.getNode(inRef)
    inTarget = tkc.getNode(inTarget)

    if mc.objExists(inTarget.name() + "_Left"):
        mc.delete(inTarget.name() + "_Left")
    leftMesh = duplicateAndClean(inTarget.name(), inTarget.name() + "_Left")
    matchPointPositions(inRef, pc.PyNode(leftMesh), True, True, treshold=treshold, interp=interp)

    if mc.objExists(inTarget.name() + "_Right"):
        mc.delete(inTarget.name() + "_Right")
    rightMesh = duplicateAndClean(inTarget.name(), inTarget.name() + "_Right")
    matchPointPositions(inRef, pc.PyNode(rightMesh), True, False, treshold=treshold, interp=interp)

    return (leftMesh, rightMesh)

@tc.deprecated("Old shapes toolkit, use ShapeVectors API instead")
def getCorrectives(inPose=""):
    pattern = POSE_GRP_NAME
    if inPose != "":
        pattern = POSE_GRP_NAME.format(inPose)
    else:
        pattern = POSE_GRP_NAME.format("*")

    groups = mc.ls(pattern, transforms=True)

    correctives = {}

    editPattern = EDIT_MESH_NAME.format("(.*)", "{0}")
    for group in groups:
        poseName = inPose
        if inPose == "":
            searchObj = re.search( pattern.replace("*", "(.*)"), group)
            poseName = searchObj.groups(0)[0]

        correctives[poseName] = []
        children = mc.listRelatives(group, children=True)
        if children != None:
            for child in children:
                searchObj = re.search( editPattern.format(poseName), child)
                if searchObj:
                    meshName = searchObj.groups(0)[0]
                    correctives[poseName].append(meshName)

    return correctives

def getDeltasObjects(inPose=""):
    correctives = getCorrectives(inPose)

    deltas = []

    for pose in correctives.keys():
        for corrective in correctives[pose]:
            correcName = DELTA_MESH_NAME.format(corrective, pose)
            if mc.objExists(correcName + "_Left") or mc.objExists(correcName + "_Right"):
                if mc.objExists(correcName + "_Left"):
                    if not correcName + "_Left" in deltas:
                        deltas.append(correcName + "_Left")
                else:
                    tkLogger.warning("{0} does not exist !!".format(correcName + "_Left"))

                if mc.objExists(correcName + "_Right"):
                    if not correcName + "_Right" in deltas:
                        deltas.append(correcName + "_Right")
                else:
                    tkLogger.warning("{0} does not exist !!".format(correcName + "_Right"))
            else:
                if mc.objExists(correcName):
                    if not correcName in deltas:
                        deltas.append(correcName)
                else:
                    tkLogger.warning("{0} does not exist !!".format(correcName))

    return deltas

def storeConnections(inNode):
    cons = []
    
    couples = pc.listConnections(inNode, connections=True, plugs=True)
    
    for couple in couples:
        inAlias = couple[0].name()
        outAlias = couple[1].name()
        doStore = False

        if ".weight[" in couple[0].name():
            inAlias = pc.aliasAttr(couple[0], query=True)
            if inAlias != "":
                inAlias = couple[0].node().name() + "." + inAlias
                doStore=True
            else:
                tkLogger.warning("Cannot find alias for attribute {0}".format(couple[0].name()))

        if ".weight[" in couple[1].name():
            outAlias = pc.aliasAttr(couple[1], query=True)
            if outAlias != "":
                outAlias = couple[1].node().name() + "." + outAlias
                doStore=True
            else:
                tkLogger.warning("Cannot find alias for attribute {0}".format(couple[1].name()))

        if doStore:
            cons.append((inAlias, outAlias))

    return cons

def resetConnections(inNode, inConnections):
    errors = "" 
    for couple in inConnections:
        try:
            mc.connectAttr(couple[1], couple[0], force=True)
        except Exception as e:
            errors += str(e) + "\r\n"

    return errors

def getRigMesh(inMeshName):
    rigMesh = inMeshName

    matchObj = re.match(EDIT_MESH_NAME.format("(.*)", "(.*)"), rigMesh)
    if matchObj:
        rigMesh = matchObj.groups(0)[0]

    if mc.objExists(rigMesh):
        return rigMesh

    meshes = mc.ls("*:{0}".format(rigMesh))
    if len(meshes) > 0:
        return meshes[0]

    return None

def plugMeshes(shape1, shape2):
    oldCons = mc.listConnections("{0}.inMesh".format(shape2))
    if oldCons == None or len(oldCons) == 0:
        mc.connectAttr("{0}.outMesh".format(shape1), "{0}.inMesh".format(shape2), force=True)

def muteDeformers(inMeshName):
    envelopes = {}
    defs = mc.listHistory(inMeshName, gl=True, pdo=True, lf=True, f=False, il=2)
    if defs != None:
        for deformer in defs:
            if pc.objExists(deformer):
                if mc.attributeQuery("envelope" , node=deformer, exists=True):
                    attrName = "{0}.envelope".format(deformer)
                    envelopes[deformer] = mc.getAttr(attrName)
                    mc.setAttr(attrName, 0.0)

    return envelopes

def restoreDeformers(inMeshName, inDeformers):
    for envelope in inDeformers.keys():
        if envelope != "":
            mc.setAttr("{0}.envelope".format(envelope), inDeformers[envelope])

def getOrCreateRefMesh(inMeshName):
    refMesh = MESH_REF_NAME.format(inMeshName)
    if mc.objExists(refMesh):
        return refMesh

    rigMesh = getRigMesh(inMeshName)
    if rigMesh == None:
        tkLogger.warning("Can't get rig mesh for {0}".format(inMeshName))
        return None

    refMesh = duplicateAndClean(rigMesh, refMesh)
    pc.parent(refMesh, world=True)
    tkc.gator([pc.PyNode(refMesh)], pc.PyNode(rigMesh), inCopyMatrices=True, inDirectCopy=True)
    mc.setAttr("{0}.visibility".format(refMesh), False)

    #Replug in every inMesh ?

    return refMesh

def matchOneOf(inString, inPatterns):
    for pattern in inPatterns:
        if re.match(pattern, inString):
            return True

    return False

"""
import tkBlendShapes
reload(tkBlendShapes)

EYELASHESPOLYS = [941,942,943,944,945,946,947,948,949,950,951,952,953,1022,2114,2115,2116,2117,2118,2119,2120,2121,2122,2123,2124,2125,2126,2141]

tkBlendShapes.copyBS("mod:malik_body_Under_BS", "mod:malik_eyeLash_Under", inCreateBlendShape=False, inBsFilters=[".*Left_Upperblink_Dwn",".*Right_Upperblink_Dwn"], inPolySubSet=EYELASHESPOLYS, inPolySubSetReference="mod:malik_body")
"""

def copyBS(inBlendShape, inTarget, inCreateBlendShape=True, inDeleteTargets=True, inBsFilters=None, inPolySubSet=None, inPolySubSetReference=None, **kwargs):
    mc.undoInfo(openChunk=True)

    sourceMesh = getSource(inBlendShape)
    sourceTransform = mc.listRelatives(sourceMesh, parent=True)[0]
    envelopes = muteDeformers(sourceMesh)
    
    mc.setAttr("{0}.envelope".format(inBlendShape), 1.0)

    aliases = mc.aliasAttr(inBlendShape, query=True)

    #store and remove weight connections if we have any on targets
    weightAttrs = [aliases[i*2] for i in range(len(aliases)/2)]
    inBlendShapeNode = pc.PyNode(inBlendShape)
    cons = tkc.getNodeConnections(inBlendShapeNode, *weightAttrs, inDisconnect=True)

    #reset all targets
    oldValues = {}
    for weightAttr in weightAttrs:
        attrName = "{0}.{1}".format(inBlendShape, weightAttr)
        oldValues[attrName] = mc.getAttr(attrName)
        mc.setAttr(attrName, 0)

    targets = []
    for i in range(len(aliases)/2):
        alias = aliases[i*2]

        if inBsFilters is None or matchOneOf(alias, inBsFilters):
            dupe = duplicateAndClean(inTarget, alias)
            intermediate = None
            wraps = []

            if not inPolySubSet is None:
                sourceRef = inPolySubSetReference or sourceTransform

                nFaces = mc.polyEvaluate(sourceRef, face=True)
                intermediate = duplicateAndClean(sourceRef, sourceRef + "_intermediate")
                mc.delete(["{0}.f[{1}]".format(intermediate, i) for i in range(nFaces) if not i in inPolySubSet])

                #Wrap subset on sourceMesh
                mc.select([intermediate, sourceMesh], replace=True)
                pc.mel.eval("CreateWrap")
                wrap = None
                wraps.extend(mc.ls(mc.listHistory(intermediate, gl=True, pdo=True, lf=True, f=False, il=2), type="wrap"))

                #final Wrap
                mc.select([dupe, intermediate], replace=True)
                pc.mel.eval("CreateWrap")
                wrap = None
                wraps.extend(mc.ls(mc.listHistory(dupe, gl=True, pdo=True, lf=True, f=False, il=2), type="wrap"))
            else:
                mc.select([dupe, sourceMesh], replace=True)
                pc.mel.eval("CreateWrap")
                wrap = None
                wraps.extend(mc.ls(mc.listHistory(dupe, gl=True, pdo=True, lf=True, f=False, il=2), type="wrap"))

            if len(wraps) > 0:
                for wrap in wraps:
                    mc.setAttr("{0}.falloffMode".format(wrap), kwargs.get("falloffMode", 0))
                    mc.setAttr("{0}.autoWeightThreshold".format(wrap), 0)
                    mc.setAttr("{0}.maxDistance".format(wrap), 0)

                attrName = "{0}.{1}".format(inBlendShape, alias)
                mc.setAttr(attrName, 1.0)

                mc.delete(dupe , ch=True)
                if mc.objExists(sourceTransform + "Base"):
                    mc.delete(sourceTransform + "Base")

                if not intermediate is None:
                    mc.delete(intermediate)

                    if mc.objExists(intermediate + "Base"):
                        mc.delete(intermediate + "Base")

                mc.setAttr(attrName, 0.0)
                targets.append(dupe)
            else:
                tkLogger.warning("Cannot find wrap !")
                mc.delete(dupe)

    bsNode = None

    if len(targets) > 0:
        if inCreateBlendShape:
            args = targets[:]
            args.append(inTarget)
            ns = ""
            if ":" in inTarget:
                ns = inTarget.split(":")[0]+":"
            bsNode = mc.blendShape(*args, name=ns + inBlendShape.split(":")[-1])

            if inDeleteTargets:
                mc.delete(targets)
    else:
        tkLogger.warning("Cannot copy any targets !")

    #reset all targets
    for key in oldValues.keys():
        mc.setAttr(key, oldValues[key])

    #Restore weight connections
    tkc.setNodeConnections(cons)

    restoreDeformers(sourceMesh, envelopes)

    mc.undoInfo(closeChunk=True)

    return bsNode if inCreateBlendShape else targets

def editCorrective(inMeshName, inPose, inCharName, inKeySet):
    #drop ns
    inMeshName = inMeshName.split(":")[-1]

    correctives = getCorrectives(inPose="")

    rigMesh = getRigMesh(inMeshName)
    if rigMesh == None:
        tkLogger.warning("Can't get rig mesh for {0}".format(inMeshName))
        return False

    grpName = POSE_GRP_NAME.format(inPose)
    if not inPose in correctives:
        mc.group(name=grpName, empty=True)

    editMeshName = EDIT_MESH_NAME.format(inMeshName, inPose)
    if not mc.objExists(editMeshName):
        #Make sure every controller/deformer is at 0 before duplication
        anim = tkRig.savePose(inCharName, inKeySet)
        tkRig.resetAll(inCharName, inKeySet)
        refMesh = getOrCreateRefMesh(inMeshName)
        
        editMesh = duplicateAndClean(refMesh, editMeshName)
        mc.parent(editMesh, grpName)
        plugMeshes(refMesh, editMesh)
        
        #Show edit mesh
        mc.setAttr("{0}.visibility".format(editMesh), True)

        tkRig.applyPose(anim)
    else:
        mc.select(editMeshName)

    #Manage visibilities
    for pose in correctives:
        mc.setAttr("{0}.visibility".format(POSE_GRP_NAME.format(pose)), pose == inPose)

    #Hide original mesh
    mc.setAttr("{0}.visibility".format(rigMesh), False)

    return True

def storeDeltas(inMeshName, inPose, inTreshold):
    rigMesh = getRigMesh(inMeshName)
    refMesh = getOrCreateRefMesh(inMeshName)

    editMeshName = EDIT_MESH_NAME.format(inMeshName, inPose)
    if not mc.objExists(editMeshName):
        tkLogger.warning("Can't get corrective mesh ({0})".format(editMeshName))
        return False

    dupe = duplicateAndClean(editMeshName, "{0}_dupe".format(editMeshName))

    deltaMeshName = DELTA_MESH_NAME.format(inMeshName, inPose)
    if mc.objExists(deltaMeshName):
        mc.delete(deltaMeshName)

    deltaMesh = pc.extractDeltas(s=refMesh, c=dupe)
    mc.rename(deltaMesh, deltaMeshName)
    try:
        mc.parent(deltaMeshName, POSE_GRP_NAME.format(inPose))
    except:
        pass

    mc.delete(dupe)
    #Cut right/Left
    envelopes = muteDeformers(refMesh)
    cutLeftRight(pc.PyNode(refMesh), pc.PyNode(deltaMeshName), treshold=inTreshold)
    restoreDeformers(refMesh, envelopes)

    return True

def updateBs(inMeshName, suffix="_corrective_TestingBS"):
    rigMesh = getRigMesh(inMeshName)

    connections = []
    blendShapes = mc.ls(mc.listHistory(rigMesh, gl=True, pdo=True, lf=True, f=False, il=2), type="blendShape")
    for blendShape in blendShapes:
        if blendShape == rigMesh+suffix:
            connections = storeConnections(pc.PyNode(blendShape))
            mc.delete(blendShape)
            break

    deltas = getDeltasObjects()

    args = []
    for delta in deltas:
        if re.match(DELTA_MESH_NAME.format(inMeshName, "(.*)"), delta):
            args.append(delta)

    args.append(rigMesh)

    bs = mc.blendShape(*args, name=rigMesh+suffix)
    errors = resetConnections(bs, connections)

    if len(errors) > 0:
        tkLogger.warning(errors)

    tkc.reorderDeformers(rigMesh)

def stopEditCorrective(inMeshName, inPose, inCharName, inKeySet, inTreshold=2.0, inStore=True):
    #drop ns
    inMeshName = inMeshName.split(":")[-1]

    correctives = getCorrectives(inPose="")

    rigMesh = getRigMesh(inMeshName)

    if rigMesh == None:
        tkLogger.warning("Can't get rig mesh for {0}".format(inMeshName))
        return False

    inMeshName = rigMesh.split(":")[-1]

    if not inStore:
        #Manage visibilities
        for pose in correctives:
            mc.setAttr("{0}.visibility".format(POSE_GRP_NAME.format(pose)), False)

        #Show original mesh
        mc.setAttr("{0}.visibility".format(rigMesh), True)
        mc.select(rigMesh)
        return True

    #Store delta
    if not storeDeltas(inMeshName, inPose, inTreshold):
        return False

    #Manage visibilities
    for pose in correctives:
        mc.setAttr("{0}.visibility".format(POSE_GRP_NAME.format(pose)), False)

    #Update/create targets on original mesh
    updateBs(inMeshName)

    #Show original mesh
    mc.setAttr("{0}.visibility".format(rigMesh), True)
    mc.select(rigMesh)

    return True

def exportBS(inCharName, projectPath, assetName, modPattern, skippedAttrList=""):
    deltas = getDeltasObjects(inPose="")

    if len(deltas) == 0:
        return "Can't find any correctives"

    geoFolder = os.path.join(projectPath, "Assets", assetName, "Data")

    if not os.path.isdir(geoFolder):
        return "Geo folder does not exists !! ({0})".format(geoFolder)

    filePattern = modPattern.replace("$ASSETNAME", assetName)

    geoFile = None
    for fileCandidate in os.listdir(geoFolder):
        if fnmatch.fnmatch(fileCandidate, filePattern):
            geoFile = fileCandidate

    if geoFile == None:
        return "Can't find file with pattern '{0}' in '{1}'".format(filePattern, geoFolder)

    path = os.path.join(geoFolder, geoFile)

    mc.select(deltas)

    ext = os.path.splitext(geoFile)[1]

    pc.system.exportSelected(path.replace(ext, "_CorrectivesDeltas"+ext), type="mayaAscii", force=True, constructionHistory=True, channels=True, constraints=True, expressions=True, shader=True, preserveReferences=True)

    rslt = mc.confirmDialog( title='Geo model opening', message="Geo scene will be opened for integration, do you want to save current scene ?", button=['Yes','No', 'Cancel'], defaultButton='Yes', cancelButton='Cancel', dismissString='Cancel' )
    
    if rslt == "Cancel":
        return "Cancelled by user (Correctives were exported to '{0}')".format(path.replace(ext, "_CorrectivesDeltas"+ext))

    if rslt == "Yes":
        currentScene = os.path.abspath(mc.file(q=True, sn=True))
        if not os.path.isfile(currentScene):
            return "File is not saved ! Exiting  (Correctives were exported to '{0}')".format(path.replace(ext, "_CorrectivesDeltas"+ext))
        
        pc.system.saveAs(currentScene, force=True)

    pc.system.openFile(path, force=True)

    pc.system.importFile(path.replace(ext, "_CorrectivesDeltas"+ext))

    objs_deltas = {}

    ns = os.path.splitext(geoFile)[0]

    cnt = 0
    for delta in deltas:
        matchObj = re.match(DELTA_MESH_NAME.format("(.*)", "(.*)"), delta)
        if matchObj:
            obj = matchObj.groups(0)[0]
            pose = matchObj.groups(0)[1]

            fullName = ns+":"+obj
            if mc.objExists(fullName):
                if not fullName in objs_deltas:
                    objs_deltas[fullName] = {"poses":{}, "name":obj}

                if not pose in objs_deltas[fullName]["poses"]:
                    objs_deltas[fullName]["poses"][pose] = {"deltas":[]}

                objs_deltas[fullName]["poses"][pose]["deltas"].append(delta)
                cnt+=1

    for obj in objs_deltas.keys():
        deltas = objs_deltas[obj]

        connections = []

        bsNode = None

        blendShapes = mc.ls(mc.listHistory(obj, gl=True, pdo=True, lf=True, f=False, il=2), type="blendShape")
        for blendShape in blendShapes:
            if blendShape == obj+"_correctiveBS":
                connections = storeConnections(pc.PyNode(blendShape))
                #pc.delete(blendShape)
                bsNode = blendShape
                break

        shapesNames = []
        for pose in deltas["poses"].keys():
            for i in range(len(deltas["poses"][pose]["deltas"])):
                shapeName = deltas["name"] + "_" + pose
                shapeName = deltas["poses"][pose]["deltas"][i].replace(DELTA_MESH_NAME.format(deltas["name"], pose), shapeName)
                shapeName = mc.rename(deltas["poses"][pose]["deltas"][i], shapeName)
                shapesNames.append(shapeName)

        args = shapesNames[:]
        args.append(obj)

        if bsNode == None:
            bsNode = mc.blendShape(*args, name=obj+"_correctiveBS")[0]
        else:
            for shapeName in shapesNames:
                #rename target to avoid name clash
                index = getBSIndexFromTarget(bsNode, shapeName)
                if index != None:#Reuse target
                    shapeDupeName = mc.rename(shapeName, shapeName + "_RENAMED")
                    shape = editTarget(bsNode, shapeName)
                    matchPointPositions(pc.PyNode(shapeDupeName), pc.PyNode(shape))
                    mc.delete(shape.name())
                    mc.rename(shapeDupeName, shapeName)
                else:#New target
                    nextFreeIndex = getFirstAvailableIndex(bsNode)
                    mc.blendShape(obj, edit=True, target=[obj, nextFreeIndex, shapeName, 1.0])

        mc.delete(shapesNames)

        tkc.reorderDeformers(obj)

        resetConnections(obj+"_correctiveBS", connections)

        rootName = filePattern.split(".")[0]
        skippedAttrs = skippedAttrList.split("|")

        root = pc.PyNode("{0}:{0}_Root".format(rootName))
        for shapeName in shapesNames:
            realAttrName = shapeName.replace(obj.split(":")[-1] + "_", "")
            if skippedAttrs == None or not realAttrName in skippedAttrs:
                realName = tkc.addParameter(inobject=root, name=ns + "_" + realAttrName, inType="double", default=0, min=-1, max = 2, softmin=0, softmax=1, nicename="", expose=True, containerName="RigParameters", readOnly=False, booleanType=0, skipIfExists=True)
                try:
                    mc.connectAttr(realName, bsNode + "." + shapeName, force=True)
                except:
                    pass

    roots = mc.ls(POSE_GRP_NAME.format("*"), transforms=True)

    if len(roots) > 0:
        mc.delete(roots)

    return "Successfully added {0} blendShape targets on {1} objects ({2})".format(cnt, len(objs_deltas), ",".join(objs_deltas.keys()))

def updateScene(inTreshold=2.0):
    correctives = getCorrectives()

    meshes = []

    nRebuilds = 0

    for poseName, meshList in correctives.items():
        for mesh in meshList:
            nRebuilds += 1
            if not mesh in meshes:
                meshes.append(mesh)

    steps = nRebuilds*2 + len(meshes) * 2

    if steps > 0:
        gMainProgressBar = pc.mel.eval('$tmp = $gMainProgressBar')
        pc.progressBar( gMainProgressBar,
            edit=True,
            beginProgress=True,
            isInterruptable=True,
            status="Rebuilding correctives",
            maxValue=steps )
            
        #Rebuild refMeshes
        tkLogger.debug("Rebuild refMeshes")
        for mesh in meshes:
            refMesh = MESH_REF_NAME.format(mesh)
            rigMesh = getRigMesh(mesh)
            tkLogger.debug(" - Rebuild " + MESH_REF_NAME.format(mesh))
            pc.progressBar(gMainProgressBar, edit=True, step=1)
            
            if mc.objExists(refMesh):
                #mc.delete(refMesh)
                tkc.gator([pc.PyNode(refMesh)], pc.PyNode(rigMesh), inCopyMatrices=True, inDirectCopy=True)
            else:
                getOrCreateRefMesh(mesh)

        #Rebuild correctives
        tkLogger.debug("Rebuild correctives")
        for mesh in meshes:
            refMeshName = MESH_REF_NAME.format(mesh)
            for poseName, meshList in correctives.items():
                if mesh in meshList:
                    editMeshName = EDIT_MESH_NAME.format(mesh, poseName)
                    tkLogger.debug(" - Rebuild " + editMeshName)
                    plugMeshes(refMeshName, editMeshName)
                    
                    correcName = DELTA_MESH_NAME.format(mesh, poseName)
                    tkLogger.debug("    - Extract " + correcName)
                    pc.progressBar(gMainProgressBar, edit=True, step=2)
                    
                    storeDeltas(mesh, poseName, inTreshold)
            
            pc.progressBar(gMainProgressBar, edit=True, step=1)
            updateBs(mesh)

        pc.progressBar(gMainProgressBar, edit=True, endProgress=True)

#Constants
DEFAULT_SHORT_TRESHOLD = .15
DEFAULT_MID_TRESHOLD = .3
DEFAULT_WIDE_TRESHOLD = 1.3

SHORT_TRESHOLD = DEFAULT_SHORT_TRESHOLD
MID_TRESHOLD = DEFAULT_MID_TRESHOLD
WIDE_TRESHOLD = DEFAULT_WIDE_TRESHOLD

#Constants, functions needs to take strings and not nodes, just an example (from WRT)
'''
BS = [
    {"source":"brow_Dn",      "function":(cutLeftRight, "$targetNode", "$sourceNode", MID_TRESHOLD), "outputs":[
        {"function":(cutBsFromInfluences, "$sourceNode", "$targetNode", (tkc.getNode("L_browA"), tkc.getNode("L_browB"), tkc.getNode("L_browC"), tkc.getNode("L_browD"), tkc.getNode("L_browE")), tkc.getNode("L_browCut")), "outputs":[{},{},{},{},{}]},
        {"function":(cutBsFromInfluences, "$sourceNode", "$targetNode", (tkc.getNode("R_browA"), tkc.getNode("R_browB"), tkc.getNode("R_browC"), tkc.getNode("R_browD"), tkc.getNode("R_browE")), tkc.getNode("R_browCut")), "outputs":[{},{},{},{},{}]},
    ]},
    {"source":"brow_In",      "function":(cutLeftRight, "$targetNode", "$sourceNode", SHORT_TRESHOLD), "outputs":[{},{}]},
    {"source":"brow_Out",      "function":(cutLeftRight, "$targetNode", "$sourceNode", SHORT_TRESHOLD), "outputs":[{},{}]},
    {"source":"brow_Up",      "function":(cutLeftRight, "$targetNode", "$sourceNode", MID_TRESHOLD), "outputs":[
        {"function":(cutBsFromInfluences, "$sourceNode", "$targetNode", (tkc.getNode("L_browA"), tkc.getNode("L_browB"), tkc.getNode("L_browC"), tkc.getNode("L_browD"), tkc.getNode("L_browE")), tkc.getNode("L_browCut")), "outputs":[{},{},{},{},{}]},
        {"function":(cutBsFromInfluences, "$sourceNode", "$targetNode", (tkc.getNode("R_browA"), tkc.getNode("R_browB"), tkc.getNode("R_browC"), tkc.getNode("R_browD"), tkc.getNode("R_browE")), tkc.getNode("R_browCut")), "outputs":[{},{},{},{},{}]},
    ]},

    {"source":"cheekBone_Dn",      "function":(cutLeftRight, "$targetNode", "$sourceNode", SHORT_TRESHOLD), "outputs":[
        {"function":(cutBsFromInfluences, "$sourceNode", "$targetNode", (tkc.getNode("L_cheekBoneA"), tkc.getNode("L_cheekBoneB"), tkc.getNode("L_cheekBoneC")), tkc.getNode("cheekBoneCut")), "outputs":[{},{},{}]},
        {"function":(cutBsFromInfluences, "$sourceNode", "$targetNode", (tkc.getNode("R_cheekBoneA"), tkc.getNode("R_cheekBoneB"), tkc.getNode("R_cheekBoneC")), tkc.getNode("cheekBoneCut")), "outputs":[{},{},{}]},
    ]},
    {"source":"cheekBone_In",      "function":(cutLeftRight, "$targetNode", "$sourceNode", SHORT_TRESHOLD), "outputs":[{},{}]},
    {"source":"cheekBone_Out",      "function":(cutLeftRight, "$targetNode", "$sourceNode", SHORT_TRESHOLD), "outputs":[{},{}]},
    {"source":"cheekBone_Up",      "function":(cutLeftRight, "$targetNode", "$sourceNode", SHORT_TRESHOLD), "outputs":[
        {"function":(cutBsFromInfluences, "$sourceNode", "$targetNode", (tkc.getNode("L_cheekBoneA"), tkc.getNode("L_cheekBoneB"), tkc.getNode("L_cheekBoneC")), tkc.getNode("cheekBoneCut")), "outputs":[{},{},{}]},
        {"function":(cutBsFromInfluences, "$sourceNode", "$targetNode", (tkc.getNode("R_cheekBoneA"), tkc.getNode("R_cheekBoneB"), tkc.getNode("R_cheekBoneC")), tkc.getNode("cheekBoneCut")), "outputs":[{},{},{}]},
    ]},

    {"source":"cheek_Bw",      "function":(cutLeftRight, "$targetNode", "$sourceNode", SHORT_TRESHOLD), "outputs":[{},{}]},
    {"source":"cheek_Dn",      "function":(cutLeftRight, "$targetNode", "$sourceNode", SHORT_TRESHOLD), "outputs":[{},{}]},
    {"source":"cheek_Fw",      "function":(cutLeftRight, "$targetNode", "$sourceNode", SHORT_TRESHOLD), "outputs":[{},{}]},
    {"source":"cheek_In",      "function":(cutLeftRight, "$targetNode", "$sourceNode", SHORT_TRESHOLD), "outputs":[{},{}]},
    {"source":"cheek_Out",      "function":(cutLeftRight, "$targetNode", "$sourceNode", SHORT_TRESHOLD), "outputs":[{},{}]},
    {"source":"cheek_Up",      "function":(cutLeftRight, "$targetNode", "$sourceNode", SHORT_TRESHOLD), "outputs":[{},{}]},

    {"source":"chin_Dn" },
    {"source":"chin_Up" },

    {"source":"jawMuscle",      "function":(cutLeftRight, "$targetNode", "$sourceNode", SHORT_TRESHOLD), "outputs":[{},{}]},
    {"source":"jawSide_Lft" },
    {"source":"jawSide_Rgt" },
    {"source":"jaw_Bw" },
    {"source":"jaw_Dn" }, 
    {"source":"jaw_Fw" },
    {"source":"jaw_Up" },

    {"source":"lowerEyelid_Dn",      "function":(cutLeftRight, "$targetNode", "$sourceNode", SHORT_TRESHOLD), "outputs":[
        {"function":(cutBsFromInfluences, "$sourceNode", "$targetNode", (tkc.getNode("L_eyeLidA"), tkc.getNode("L_eyeLidB"), tkc.getNode("L_eyeLidC")), tkc.getNode("eyeLidCut")), "outputs":[{},{},{}]},
        {"function":(cutBsFromInfluences, "$sourceNode", "$targetNode", (tkc.getNode("R_eyeLidA"), tkc.getNode("R_eyeLidB"), tkc.getNode("R_eyeLidC")), tkc.getNode("eyeLidCut")), "outputs":[{},{},{}]},
    ]},
    {"source":"lowerEyelid_Up",      "function":(cutLeftRight, "$targetNode", "$sourceNode", SHORT_TRESHOLD), "outputs":[
        {"function":(cutBsFromInfluences, "$sourceNode", "$targetNode", (tkc.getNode("L_eyeLidA"), tkc.getNode("L_eyeLidB"), tkc.getNode("L_eyeLidC")), tkc.getNode("eyeLidCut")), "outputs":[{},{},{}]},
        {"function":(cutBsFromInfluences, "$sourceNode", "$targetNode", (tkc.getNode("R_eyeLidA"), tkc.getNode("R_eyeLidB"), tkc.getNode("R_eyeLidC")), tkc.getNode("eyeLidCut")), "outputs":[{},{},{}]},
    ]},
    
    {"source":"lowerLipCenter_Dn" },
    {"source":"lowerLipCenter_Up" },

    {"source":"lowerLipCorner_Dn",      "function":(cutLeftRight, "$targetNode", "$sourceNode", MID_TRESHOLD), "outputs":[{},{}]},
    {"source":"lowerLipCorner_Up",      "function":(cutLeftRight, "$targetNode", "$sourceNode", MID_TRESHOLD), "outputs":[{},{}]},
    {"source":"lowerLipCurl_Bw",      "function":(cutLeftRight, "$targetNode", "$sourceNode", MID_TRESHOLD), "outputs":[{},{}]},
    {"source":"lowerLipCurl_Fw",      "function":(cutLeftRight, "$targetNode", "$sourceNode", MID_TRESHOLD), "outputs":[{},{}]},
    {"source":"lowerLipPuff_Bw",      "function":(cutLeftRight, "$targetNode", "$sourceNode", MID_TRESHOLD), "outputs":[{},{}]},
    {"source":"lowerLipPuff_Fw",      "function":(cutLeftRight, "$targetNode", "$sourceNode", MID_TRESHOLD), "outputs":[{},{}]},
    {"source":"lowerLipSide_Dn",      "function":(cutLeftRight, "$targetNode", "$sourceNode", MID_TRESHOLD), "outputs":[{},{}]},
    {"source":"lowerLipSide_Up",      "function":(cutLeftRight, "$targetNode", "$sourceNode", MID_TRESHOLD), "outputs":[{},{}]},

    {"source":"lowerLip_Bw",      "function":(cutLeftRight, "$targetNode", "$sourceNode", MID_TRESHOLD), "outputs":[{},{}]},
    #{"source":"lowerLip_Dn",      "function":(cutLeftRight, "$targetNode", "$sourceNode", MID_TRESHOLD), "outputs":[{},{}]},
    {"source":"lowerLip_Fw",      "function":(cutLeftRight, "$targetNode", "$sourceNode", MID_TRESHOLD), "outputs":[{},{}]},
    #{"source":"lowerLip_Up",      "function":(cutLeftRight, "$targetNode", "$sourceNode", MID_TRESHOLD), "outputs":[{},{}]},

    {"source":"mouthCorner_Dn",      "function":(cutLeftRight, "$targetNode", "$sourceNode", MID_TRESHOLD), "outputs":[{},{}]},
    {"source":"mouthCorner_Up",      "function":(cutLeftRight, "$targetNode", "$sourceNode", MID_TRESHOLD), "outputs":[{},{}]},
    {"source":"mouthRot_Ng" },
    {"source":"mouthRot_Ps" },
    {"source":"mouthSide_Lft" },
    {"source":"mouthSide_Rgt" },
    {"source":"mouth_Dn" },
    {"source":"mouth_In",      "function":(cutLeftRight, "$targetNode", "$sourceNode", SHORT_TRESHOLD), "outputs":[{},{}]},
    {"source":"mouth_Out",      "function":(cutLeftRight, "$targetNode", "$sourceNode", SHORT_TRESHOLD), "outputs":[{},{}]},
    {"source":"mouth_Up" },

    {"source":"neck",      "function":(cutLeftRight, "$targetNode", "$sourceNode", WIDE_TRESHOLD), "outputs":[{},{}]},
    {"source":"neckSide",      "function":(cutLeftRight, "$targetNode", "$sourceNode", WIDE_TRESHOLD), "outputs":[{},{}]},

    {"source":"noseDilate_In",      "function":(cutLeftRight, "$targetNode", "$sourceNode", SHORT_TRESHOLD), "outputs":[{},{}]},
    {"source":"noseDilate_Out",      "function":(cutLeftRight, "$targetNode", "$sourceNode", SHORT_TRESHOLD), "outputs":[{},{}]},
    {"source":"nose_Dn",      "function":(cutLeftRight, "$targetNode", "$sourceNode", SHORT_TRESHOLD), "outputs":[{},{}]},
    {"source":"nose_In",      "function":(cutLeftRight, "$targetNode", "$sourceNode", SHORT_TRESHOLD), "outputs":[{},{}]},
    {"source":"nose_Out",      "function":(cutLeftRight, "$targetNode", "$sourceNode", SHORT_TRESHOLD), "outputs":[{},{}]},
    {"source":"nose_Up",      "function":(cutLeftRight, "$targetNode", "$sourceNode", SHORT_TRESHOLD), "outputs":[{},{}]},

    {"source":"pinch",          "function":(cutLeftRight, "$targetNode", "$sourceNode", MID_TRESHOLD), "outputs":[
        {"function":(cutBsFromInfluences, "$sourceNode", "$targetNode", (tkc.getNode("L_pinchA"), tkc.getNode("L_pinchB"), tkc.getNode("L_pinchC"), tkc.getNode("L_pinchD"), tkc.getNode("L_pinchE"), tkc.getNode("L_pinchF"), tkc.getNode("L_pinchG"), tkc.getNode("L_pinchH")), tkc.getNode("L_pinchCut")), "outputs":[{},{},{},{},{},{},{},{}]},
        {"function":(cutBsFromInfluences, "$sourceNode", "$targetNode", (tkc.getNode("R_pinchA"), tkc.getNode("R_pinchB"), tkc.getNode("R_pinchC"), tkc.getNode("R_pinchD"), tkc.getNode("R_pinchE"), tkc.getNode("R_pinchF"), tkc.getNode("R_pinchG"), tkc.getNode("R_pinchH")), tkc.getNode("R_pinchCut")), "outputs":[{},{},{},{},{},{},{},{}]},
    ]},

    {"source":"snear_Dn",      "function":(cutLeftRight, "$targetNode", "$sourceNode", SHORT_TRESHOLD), "outputs":[{},{}]},
    {"source":"snear_Up",      "function":(cutLeftRight, "$targetNode", "$sourceNode", SHORT_TRESHOLD), "outputs":[{},{}]},

    {"source":"upperEyelid_Dn",      "function":(cutLeftRight, "$targetNode", "$sourceNode", SHORT_TRESHOLD), "outputs":[
        {"function":(cutBsFromInfluences, "$sourceNode", "$targetNode", (tkc.getNode("L_eyeLidA"), tkc.getNode("L_eyeLidB"), tkc.getNode("L_eyeLidC")), tkc.getNode("eyeLidCut")), "outputs":[{},{},{}]},
        {"function":(cutBsFromInfluences, "$sourceNode", "$targetNode", (tkc.getNode("R_eyeLidA"), tkc.getNode("R_eyeLidB"), tkc.getNode("R_eyeLidC")), tkc.getNode("eyeLidCut")), "outputs":[{},{},{}]},
    ]},
    {"source":"upperEyelid_Up",      "function":(cutLeftRight, "$targetNode", "$sourceNode", SHORT_TRESHOLD), "outputs":[
        {"function":(cutBsFromInfluences, "$sourceNode", "$targetNode", (tkc.getNode("L_eyeLidA"), tkc.getNode("L_eyeLidB"), tkc.getNode("L_eyeLidC")), tkc.getNode("eyeLidCut")), "outputs":[{},{},{}]},
        {"function":(cutBsFromInfluences, "$sourceNode", "$targetNode", (tkc.getNode("R_eyeLidA"), tkc.getNode("R_eyeLidB"), tkc.getNode("R_eyeLidC")), tkc.getNode("eyeLidCut")), "outputs":[{},{},{}]},
    ]},

    {"source":"upperLipCenter_Dn" },
    {"source":"upperLipCenter_Up" },

    {"source":"upperLipCorner_Dn",      "function":(cutLeftRight, "$targetNode", "$sourceNode", MID_TRESHOLD), "outputs":[{},{}]},
    {"source":"upperLipCorner_Up",      "function":(cutLeftRight, "$targetNode", "$sourceNode", MID_TRESHOLD), "outputs":[{},{}]},
    {"source":"upperLipCurl_Bw",      "function":(cutLeftRight, "$targetNode", "$sourceNode", MID_TRESHOLD), "outputs":[{},{}]},
    {"source":"upperLipCurl_Fw",      "function":(cutLeftRight, "$targetNode", "$sourceNode", MID_TRESHOLD), "outputs":[{},{}]},
    {"source":"upperLipPuff_Bw",      "function":(cutLeftRight, "$targetNode", "$sourceNode", MID_TRESHOLD), "outputs":[{},{}]},
    {"source":"upperLipPuff_Fw",      "function":(cutLeftRight, "$targetNode", "$sourceNode", MID_TRESHOLD), "outputs":[{},{}]},
    {"source":"upperLipSide_Dn",      "function":(cutLeftRight, "$targetNode", "$sourceNode", MID_TRESHOLD), "outputs":[{},{}]},
    {"source":"upperLipSide_Up",      "function":(cutLeftRight, "$targetNode", "$sourceNode", MID_TRESHOLD), "outputs":[{},{}]},
]
'''

def addBS(inObjects=None, inBetweenName=None, inBetweenValue=0.5, inComboShapes=None, inComboValues=None):
    tkc.storeSelection()
    if inObjects is None:
        inObjects = pc.selected()
    else:
        pc.select(inObjects)

    inTarget = inObjects[-1]
    blenshapes = inObjects[0:-1]
    
    ns = str(inTarget.namespace())
    if ":" in ns:
        ns = ns.replace(":", "")

    rigParamsName = ns + ":" + ns + "_Root_RigParameters"
    rigParams = None

    if not pc.objExists(rigParamsName):
        
        hierarchy = [
            {
            "name"      :ns + ":Geometries",
            "type"      :"locator",
            "parent"    :ns+":"+ns,
            "groups"    :[ns+":Hidden", ns+":Unselectable"],
            },
            {
            "name"      :ns + ":" + ns + "_Root",
            "type"      :"locator",
            "parent"    :ns + ":Geometries",
            "groups"    :[ns+":Hidden", ns+":Unselectable"],
            },
            {
            "name"      :ns + ":" + ns + "_Root_RigParameters",
            "type"      :"transform",
            "parent"    :ns + ":" + ns + "_Root",
            "groups"    :[ns+":Hidden", ns+":Unselectable"],
            "attrs"     :[
                    {"name":"tx", "type":"float", "value":None, "keyable":False},
                    {"name":"ty", "type":"float", "value":None, "keyable":False},
                    {"name":"tz", "type":"float", "value":None, "keyable":False},

                    {"name":"rx", "type":"float", "value":None, "keyable":False},
                    {"name":"ry", "type":"float", "value":None, "keyable":False},
                    {"name":"rz", "type":"float", "value":None, "keyable":False},

                    {"name":"sx", "type":"float", "value":None, "keyable":False},
                    {"name":"sy", "type":"float", "value":None, "keyable":False},
                    {"name":"sz", "type":"float", "value":None, "keyable":False},

                    {"name":"visibility", "type":"bool", "value":False, "keyable":False},
                    {"name":"inheritsTransform", "type":"bool", "value":False, "keyable":False},
                ],
            },
        ]

        hi = tkRig.buildHierarchy(hierarchy)
        rigParams = hi[ns + ":" + ns + "_Root_RigParameters"]["node"]

        pc.select(inObjects)
    else:
        rigParams = pc.PyNode(rigParamsName)

    bsName = inTarget.name() + "_BS"
    bsExists = pc.objExists(bsName)
    bsNode = None
    if not bsExists:

        bsNode = pc.blendShape(name=bsName)[0]
    else:
        bsNode = pc.PyNode(bsName)

    for blenshape in blenshapes:
        if bsExists:
            #Add target

            if not inBetweenName is None:
                #Find in between target
                index = getBSIndexFromTarget(bsName, inBetweenName)
                if index != None:
                    pc.blendShape(bsNode, edit=True, ib=True, t=(inTarget.name(), index, blenshape, inBetweenValue))
                else:
                    tkLogger.warning("Cant find index of target '{0}' on {1}".format(inBetweenName, bsName))
            
            elif not inComboShapes is None:
                # ApplyPose
                pc.setAttr(SHAPES_PARAM_FORMAT.format(rigParamsName, ns, inComboShapes[0]), inComboValues[0])
                pc.setAttr(SHAPES_PARAM_FORMAT.format(rigParamsName, ns, inComboShapes[1]), inComboValues[1])
                # Extract Deltas
                tkLogger.debug("extractDelta {} {}".format(inTarget, blenshape))
                deltaMesh = tkc.getNode(pc.extractDeltas(s=inTarget.name(), c=blenshape.name()))
                deltaMesh = deltaMesh.rename(inComboShapes[0]+"_"+inComboShapes[1]+"_Combo")
                # ResetPose
                pc.setAttr(SHAPES_PARAM_FORMAT.format(rigParamsName, ns, inComboShapes[0]), 0)
                pc.setAttr(SHAPES_PARAM_FORMAT.format(rigParamsName, ns, inComboShapes[1]), 0)
                #add Target
                indices = bsNode.weightIndexList()
                index = indices[-1] + 1 if len(indices) > 0 else 0
                pc.blendShape(bsNode, edit=True, t=(inTarget.name(), index, deltaMesh, 1.0))

                # Normalize pose 1 activator if reference value is not 1
                poseAttr1 = SHAPES_PARAM_FORMAT.format(rigParamsName, ns, inComboShapes[0])
                poseAttr1Norm = poseAttr1
                if inComboValues[0] != 1:
                    poseAttr1Norm = tkn.mul(poseAttr1, 1.0 / float(inComboValues[0]))

                poseAttr2 = SHAPES_PARAM_FORMAT.format(rigParamsName, ns, inComboShapes[1])
                poseAttr2Norm = poseAttr2
                if inComboValues[1] != 1:
                    poseAttr2Norm = tkn.mul(poseAttr2, 1.0/ float(inComboValues[1]))
                
                # Create Combinatory weight based on the maximum value of both activators
                combi =  tkn.mul(tkn.clamp(poseAttr1Norm, inMin=0.0, inMax=poseAttr2Norm), -1)
                combi >> bsNode.attr(deltaMesh.name())

            else:
                #Find existing shape index
                index = getBSIndexFromTarget(bsName, blenshape)
                if not index is None:
                    shape = mc.listRelatives(blenshape.name(), shapes=True, ni=True, path=True)[0]
                    mc.connectAttr(shape + ".worldMesh[0]", bsName + ".inputTarget[0].inputTargetGroup["+str(index)+"].inputTargetItem[6000].inputGeomTarget", force=True)
                    mc.disconnectAttr(shape + ".worldMesh[0]", bsName + ".inputTarget[0].inputTargetGroup["+str(index)+"].inputTargetItem[6000].inputGeomTarget")
                else:
                    #First available index
                    indices = bsNode.weightIndexList()
                    index = indices[-1] + 1 if len(indices) > 0 else 0
                    pc.blendShape(bsNode, edit=True, t=(inTarget.name(), index, blenshape, 1.0))
        
        shapeShortName = str(blenshape.stripNamespace())

        bsAttrName = shapeShortName

        if bsAttrName.startswith("{0}__".format(inTarget.stripNamespace())):
            bsAttrName = bsAttrName[len(inTarget.stripNamespace()) + 2:]

        if bsAttrName.startswith("{0}_".format(inTarget.stripNamespace())):
            bsAttrName = bsAttrName[len(inTarget.stripNamespace()) + 1:]

        if inBetweenName is None and inComboShapes is None and not rigParams is None:
            attrName = "{0}.{1}".format(rigParams.name(), ns + "_" + bsAttrName)
            if not pc.objExists(attrName):
                attrName = tkc.addParameter(rigParams, ns + "_" + bsAttrName)
            
            pc.PyNode(attrName) >> bsNode.attr(shapeShortName)

    tkc.loadSelection()

def bsOperations(inPreset, inTarget, inSource=None, inDryRun=False, inSkipCuts=False):
    source = inPreset.get("source", inSource)
    sourceNode = tkc.getNode(source)

    target = inTarget
    targetNode = tkc.getNode(target)

    func = inPreset.get("function")
    if not func is None and isinstance(func[0], basestring):
        func = (eval(func[0]), *func[1:])

    intermediates = []
    results = []

    args = []

    if not inSkipCuts and not func is None:
        intermediates = [sourceNode]

        args = list(func[1:])

        for i in range(len(args)):
            if args[i] == "$target":
                args[i] = target
            elif args[i] == "$targetNode":
                args[i] = targetNode
            if args[i] == "$source":
                args[i] = source
            elif args[i] == "$sourceNode":
                args[i] = sourceNode

        outs = []
        outsNumber = len(inPreset["outputs"])
        
        if inDryRun:
            tkLogger.info("DRYRUN | {0}({1}) would have been called and returned {2} results".format(func[0].__name__, ",".join([str(args) for arg in args]), outsNumber))
            outs = [targetNode] * outsNumber
        else:
            outs = func[0](*args)

        for i in range(len(inPreset["outputs"])):
            out = outs[i]
            outPreset = inPreset["outputs"][i]

            thisResults, thisIntermediates = bsOperations(outPreset, inTarget, inSource=out, inDryRun=inDryRun)
            results.extend(thisResults)

            if len(thisIntermediates) > 0:
                intermediates.extend(thisIntermediates)
    else:
        results = [sourceNode]

    tkLogger.debug("bsOperations {0}\n results = {1}".format((func[0].__name__ + "(" + ",".join([str(arg) for arg in args]) + ")" ) if not func is None else "No function", [n.name() for n in results]) ) 

    return results, intermediates

INBETWEEN_PATTERN = r".*__((?:\d_\d+)|\d)"                      #Ex. head_GEO__upperEyelid_Dn__0_5
COMBO_PATTERN = r"(.*)__((?:\d_\d+)|\d)__(.*)__((?:\d_\d+)|\d)" #Ex. head_GEO__upperEyelid_Dn__1_0__brow_Dn__1_0 (to check)
def integrateBS(inPreset=[], inTargetsDict={}, inDryRun=False, inSkipCuts=False, inClean=False):
    inTargetsDict = inTargetsDict or {}

    finalTargets = {}

    finalMeshes = []

    gMainProgressBar = pc.mel.eval('$tmp = $gMainProgressBar')

    pc.progressBar( gMainProgressBar,
    edit=True,
    beginProgress=True,
    isInterruptable=True,
    status="Integrate BS...",
    maxValue=len(inPreset) + 1)

    tkLogger.debug("### Building the final shapes ###")

    for bsPreset in inPreset:
        source = bsPreset["source"]

        tkLogger.debug("## Preset " + source)
        foundAShape = False

        targetCandidates = pc.ls(["*:*__{0}".format(source), "*__{0}".format(source)], transforms=True)

        for targetCandidate in targetCandidates:
            tkLogger.debug("# Working on " + targetCandidate.name())

            if targetCandidate.getShape() is None:
                tkLogger.warning(targetCandidate.name() + " have no shape, skipping")
                continue

            if not targetCandidate.getShape().type() in ["mesh", "nurbsSurface"]:
                tkLogger.warning(targetCandidate.name() + " shape should be mesh or nurbsSurface, skipping")
                continue

            targetName = targetCandidate.name()[:-(len(source) + 2)]
            targetNode = tkc.getNode(targetName, inConsiderNs=True)

            if not targetNode is None:
                target = targetNode.name()

                if not target in finalTargets:
                    finalTargets[target] = []
                
                foundAShape=True

                bsThisPreset = bsPreset.copy()
                bsThisPreset["source"] = targetCandidate.name()
                meshes, intermediates = bsOperations(bsThisPreset, target, inDryRun=inDryRun, inSkipCuts=inSkipCuts)

                if len(meshes) > 0:
                    finalTargets[target].extend(meshes)

                if len(intermediates) > 0:
                    finalMeshes.extend(intermediates)
            else:
                tkLogger.warning("Can't find target mesh '{0}'".format(targetName))

            #Autodetect inbetweens and combos
            siblings = pc.ls(targetCandidate.name()+"__*", transforms=True)
            
            for sibling in siblings:
                shortName = sibling.name()[len(targetName) + 2:]
                if re.match(COMBO_PATTERN, shortName) or re.match(INBETWEEN_PATTERN, shortName):
                    subPreset = bsPreset.copy()
                    subPreset["source"] = sibling.name()

                    meshes, intermediates = bsOperations(subPreset, target, inDryRun=inDryRun, inSkipCuts=inSkipCuts)

                    if len(meshes) > 0:
                        finalTargets[target].extend(meshes)

                    if len(intermediates) > 0:
                        finalMeshes.extend(intermediates)

        if not foundAShape:
            tkLogger.warning("No targets found for shape '{0}'".format(source))

        pc.progressBar(gMainProgressBar, edit=True, step=1)

    tkLogger.debug("### Integrating shapes ###")
    for targetName, blendShapes in finalTargets.items():
        target = pc.PyNode(targetName)
        tkLogger.debug("## Target " + target.name())

        if inDryRun:
            tkLogger.info("DRYRUN | target:{0}, shapes:{1}".format(targetName, blendShapes))
            continue

        renamings = {}

        inBetweens = []
        inCombos = []

        realBlendShapes = []

        for blendShape in blendShapes:
            tkLogger.debug("# Working on " + blendShape.name())
            renamings[blendShape.name()] = blendShape

            for origName, newName in inTargetsDict.items():
                if origName in blendShape.name():
                    blendShape.rename(blendShape.name().replace(origName, newName))
                    break

            #remove target prefix
            blendShape.rename(blendShape.name().replace(str(target.stripNamespace()) + "__", ""))
            inCombosMatch = re.match(COMBO_PATTERN, blendShape.name())
            inBetweenMatch = re.match(INBETWEEN_PATTERN, blendShape.name())
            
            #Manage inBetweens
            if inCombosMatch:
                tkLogger.debug(" Combo match : name " + blendShape.name())
                activator1 = inCombosMatch.groups()[0] + blendShape.name()[inCombosMatch.end(4):]
                activator2 = inCombosMatch.groups()[2] + blendShape.name()[inCombosMatch.end(4):]
                value1 = eval(inCombosMatch.groups()[1].replace("_", "."))
                value2 = eval(inCombosMatch.groups()[3].replace("_", "."))
                tkLogger.debug("  Combo from Shape " + activator1 + " " + activator2)
                tkLogger.debug("  Combo values " + str(value1) + " " + str(value2))
                inCombos.append((blendShape, activator1, activator2, value1, value2))
            elif inBetweenMatch:
                tkLogger.debug(" inBetween match : name " + blendShape.name())
                refBsName = blendShape.name()[:inBetweenMatch.start(1)-2] + blendShape.name()[inBetweenMatch.end(1):]
                tkLogger.debug("  inBetween refBs " + refBsName)
                value = eval(inBetweenMatch.groups()[0].replace("_", "."))
                tkLogger.debug("  inBetween value " + str(value))
                inBetweens.append((blendShape, refBsName, value))
            else:
                realBlendShapes.append(blendShape)

        addBS(realBlendShapes + [target])

        #Integrate inBetweens
        for inBetween, inBetweenName, inBetweenValue in inBetweens:
            addBS([inBetween, target], inBetweenName, inBetweenValue)

        #Integrate combos
        for inBlendShape, comboShape1, comboShape2, value1, value2 in inCombos:
            addBS([inBlendShape, target], inComboShapes=(comboShape1, comboShape2), inComboValues=(value1, value2))

        #Restore original names
        for origName, mesh in renamings.items():
            mesh.rename(origName)
            finalMeshes.append(mesh)

    pc.progressBar(gMainProgressBar, edit=True, step=1)
    pc.progressBar(gMainProgressBar, edit=True, endProgress=True)

    if inClean:
        pc.delete(finalMeshes)
    else:
        pc.select(finalMeshes)

def buildBSScene(inPreset=[], inSourceObjs=None, inOffset=[20.0, 0.0, 0.0]):
    """TODO : cuts ?"""
    if inSourceObjs is None:
        inSourceObjs = [n.name() for n in pc.ls(sl=True)]

    gMainProgressBar = pc.mel.eval('$tmp = $gMainProgressBar')
    pc.progressBar( gMainProgressBar,
    edit=True,
    beginProgress=True,
    isInterruptable=True,
    status="Build BS scene",
    maxValue=len(inPreset) * len(inSourceObjs))

    cutsInfo = []

    step = inOffset[:]
    for bsPreset in inPreset:
        source = bsPreset["source"]

        for sourceObj in inSourceObjs:
            targetName = sourceObj + "__" + source
            if not pc.objExists(targetName):
                dupe = duplicateAndClean(sourceObj, inTargetName=targetName)
                pc.move(*step, dupe, r=True)

            pc.progressBar(gMainProgressBar, edit=True, step=1)
        
        for i in range(3):
            step[i] += inOffset[i]


    pc.progressBar(gMainProgressBar, edit=True, endProgress=True)

def checkBSScene(inPreset=[]):
    presetShapes = []
    shapes = {}
    for bsPreset in inPreset:
        source = bsPreset["source"]
        presetShapes.append(source)

        shapedTargets = mc.ls("::*__" + source)
        for shapedTarget in shapedTargets:
            objName = shapedTarget.split("__")[0]

            if not objName in shapes:
                shapes[objName] = []

            shapes[objName].append(source)

    presetShapes = set(presetShapes)

    for obj, shapes in shapes.items():
        if len(shapes) < len(inPreset):
            missing = presetShapes - set(shapes)
            print("{0} is missing {1} targets ({2})".format(obj, len(missing), ",".join(missing)))

#integrateBS call
'''
result = pc.promptDialog(
        title="Threshold multiplier",
        message="Left/Right cuts presets were set on Heimer, modify this multpiplier if needed",
        text="1.0",
        button=['OK', 'Cancel'],
        defaultButton='OK',
        cancelButton='Cancel',
        dismissString='Cancel')
if result == 'OK':
    value = pc.promptDialog(query=True, text=True)

    factor = None

    try:
        factor = float(value)
    except:
        pass

    if not factor is None and factor > 0.0:
        SHORT_TRESHOLD = DEFAULT_SHORT_TRESHOLD * factor
        MID_TRESHOLD = DEFAULT_MID_TRESHOLD * factor
        WIDE_TRESHOLD = DEFAULT_WIDE_TRESHOLD * factor

        print("Using thresholds : {} {} {}".format(SHORT_TRESHOLD, MID_TRESHOLD, WIDE_TRESHOLD))
        integrateBS(inPreset=BS, inSkipCuts=False)
    else:
        pc.warning("Can't read value '{0}' as valid float multiplier !. Aborting...")
'''


def targetValueToBSItemIndex(inAtValue=1.0):
    assert -5.000 <= inAtValue <= 10.00, "Maya can only handle target values from -5.0 to 10.0 !"
    return int((inAtValue+5.0)*1000)

def bSItemIndexToTargetValue(inBsItem=6000):
    assert 0 <= inBsItem <= 15000, "Maya can only handle item indices from 0 to 15000 !"
    return (inBsItem-5000)/1000.0

VERTINDICES_REG = re.compile(r".*\[(.+)\]")
def getFlatIndices(inIndices):
    flatIndices = []
    for strIndex in inIndices:
        strIndex = VERTINDICES_REG.match(strIndex).groups(0)[0]
        if ":" in strIndex:
            start, end = strIndex.split(":")
            flatIndices.extend(list(range(int(start), int(end)+1)))
        else:
            flatIndices.append(int(strIndex))

    return flatIndices

def getCombinedIndices(inIndices, inFormat="vtx[{0}]", inSort=True):
    if inSort:
        inIndices = sorted(inIndices)
    
    combinedIndices = []
    start = end = -1

    for index in inIndices:
        if start < 0:
            start = end = index
        else:
            if index == end + 1:
                end = index
            else:
                if start == end:
                    combinedIndices.append(inFormat.format(start))
                else:
                    combinedIndices.append(inFormat.format(str(start) + ":" + str(end)))
                start = end = index

    if end > 0:
        if start == end:
            combinedIndices.append(inFormat.format(start))
        else:
            combinedIndices.append(inFormat.format(str(start) + ":" + str(end)))
   
    return combinedIndices

def getIndexedVectorsValues(inIndexedVectors):
    return [inIndexedVectors[i] for i in sorted(inIndexedVectors.keys())]

def simplifyIndexedVectors(inIndexedVectors):
    return {key:value for key, value in inIndexedVectors.items() if key == 0 or value[0] > tkMath.EPSILON or value[1] > tkMath.EPSILON or value[2] > tkMath.EPSILON}

def vecInterp(inVec1, inVec2, inBlend=0.0):
    return (
        inVec1[0] * (1.0 - inBlend) + inVec2[0] * inBlend,
        inVec1[1] * (1.0 - inBlend) + inVec2[1] * inBlend,
        inVec1[2] * (1.0 - inBlend) + inVec2[2] * inBlend,
        inVec1[3] * (1.0 - inBlend) + inVec2[3] * inBlend
        )

def getShapeVectors(inTarget, inObj=None, inBlendShape=None, inAtValue=1.0):
    if inBlendShape is None:
        
        if inObj is None:
            sel = mc.ls(sl=True)
            
            assert len(sel) > 0,"No object or blendShape given, lease select at least an object or a component !"
            
            if "." in sel[0]:
                inObj, selComp = sel[0].split(".")
            else:
                inObj = sel[0]

        inBlendShape = getBsNode(inObj)

    assert not inBlendShape is None, "Can't get blendShape from object " + inObj

    if isinstance(inTarget, basestring):
        inTarget = getBSIndexFromTarget(inBlendShape, inTarget)
        if inTarget == None:
            mc.error("Can't get index from target {0} on {1}".format(inTarget, inBlendShape))

    vectors =  mc.getAttr("{0}.inputTarget[0].inputTargetGroup[{1}].inputTargetItem[{2}].inputPointsTarget".format(inBlendShape, inTarget, targetValueToBSItemIndex(inAtValue)))
    indices = mc.getAttr("{0}.inputTarget[0].inputTargetGroup[{1}].inputTargetItem[{2}].inputComponentsTarget".format(inBlendShape, inTarget, targetValueToBSItemIndex(inAtValue)))

    if vectors == None or len(vectors) == 0:
        tkLogger.warning("Target index {0} is empty or partial !".format(inTarget))
        return None

    flatIndices = getFlatIndices(indices)

    indexedVectors = {idx:vectors[i] for i, idx in enumerate(flatIndices)}

    return indexedVectors


class VECTORS_SUMMARY:
    AVERAGE = 0
    FIRST = 1

def getShapeVector(inTarget, inObj=None, inBlendShape=None, inComponents=None, inAtValue=1.0, inSummary=VECTORS_SUMMARY.AVERAGE):
    if inObj is None or inComponents is None:

        richSel = tkc.getSoftSelections()
        assert len(richSel) > 0, "Please select some points to get the vectors from !" 

        inObj, selComps = richSel[0]

        if not selComps is None and inComponents is None:
            inComponents = list(selComps.keys())

    inBlendShape = getBsNode(inObj)

    assert not inBlendShape is None, "Can't get blendShape from object " + inObj

    assert not inComponents is None, "No components given !"

    if isinstance(inTarget, basestring):
        inTarget = getBSIndexFromTarget(inBlendShape, inTarget)
        if inTarget == None:
            mc.error("Can't get index from target {0} on {1}".format(inTarget, inBlendShape))

    indexedVectors = getShapeVectors(inTarget, inObj=inObj, inBlendShape=inBlendShape, inAtValue=inAtValue)

    resultVec = None

    if inSummary == VECTORS_SUMMARY.AVERAGE:
        sumX = sumY = sumZ = 0.0
        for comp in inComponents:
            curVec = indexedVectors.get(comp, [0.0, 0.0, 0.0])
            sumX += curVec[0]
            sumY += curVec[1]
            sumZ += curVec[2]
            
        resultVec = (sumX/len(inComponents), sumY/len(inComponents), sumZ/len(inComponents), 1.0)
    else:
        resultVec = indexedVectors.get(inComponents[0], (0.0, 0.0, 0.0, 1.0))

    return resultVec

def setShapeVectors(inTarget, inObj=None, inBlendShape=None, inComponents=None, inMap=None, inOpacity=1.0, inOldVectors=None, inAtValue=1.0, inVectors=(0.0, 0.0, 0.0, 1.0)):
    if inObj is None:
        richSel = tkc.getSoftSelections()

        assert len(richSel) > 0, "Please select some points to set the shape vectors to, or a mesh to affect all its components !"

        inObj, selComps = richSel[0]

        if not selComps is None and inComponents is None:
            inComponents = list(selComps.keys())

            if inMap is None:
                inMap = list(selComps.values())

    if inComponents is None:
        inComponents = range(mc.polyEvaluate(inObj, vertex=True))
    
    if inMap is None:
        inMap = [inOpacity for i in inComponents]
    elif inOpacity < 1.0:
        inMap = [mapValue * inOpacity for mapValue in inMap]

    if inBlendShape is None:
        inBlendShape = getBsNode(inObj)

    assert not inBlendShape is None, "Can't get blendShape from object " + inObj

    if isinstance(inTarget, basestring):
        inTarget = getBSIndexFromTarget(inBlendShape, inTarget)
        if inTarget == None:
            mc.error("Can't get index from target {0} on {1}".format(inTarget, inBlendShape))

    #Set shape vectors can be given a simple vector, if it's the case, index it
    if 3 <= len(inVectors) <= 4 and not isinstance(inVectors[0], Iterable):
        inVectors = {i:inVectors[:] for i in inComponents}

    inOldVectors = inOldVectors or getShapeVectors(inTarget, inObj=inObj, inBlendShape=inBlendShape, inAtValue=inAtValue) or {}
    newVectors = inOldVectors.copy()

    for i, vertIndex in enumerate(inComponents):
        if vertIndex in inVectors:
            if inMap[i] < 1.0:
                newVectors[vertIndex] = vecInterp(inOldVectors.get(vertIndex, (0.0, 0.0, 0.0, 1.0)), inVectors[vertIndex], inMap[i])
            else:
                newVectors[vertIndex] = inVectors[vertIndex]

    vectors = getIndexedVectorsValues(newVectors)
    melCmd = "setAttr {0}.inputTarget[0].inputTargetGroup[{1}].inputTargetItem[{2}].inputPointsTarget -type pointArray {3} {4}".format(inBlendShape, inTarget, targetValueToBSItemIndex(inAtValue), len(vectors), " ".join([" ".join([str(v) for v in vec]) for vec in vectors]))
    mel.eval(melCmd)

    indices = getCombinedIndices(list(newVectors.keys()))
    melCmd = "setAttr {0}.inputTarget[0].inputTargetGroup[{1}].inputTargetItem[{2}].inputComponentsTarget -type componentList {3} {4}".format(inBlendShape, inTarget, targetValueToBSItemIndex(inAtValue), len(indices), " ".join(indices))
    mel.eval(melCmd)

VECTOR_CLIPBOARD = None
def copyShapeVector(inTarget, inObj=None, inBlendShape=None, inComponents=None, inAtValue=1.0, **kwargs):
    global VECTOR_CLIPBOARD
    VECTOR_CLIPBOARD = getShapeVector(inTarget, inObj=inObj, inBlendShape=inBlendShape, inComponents=inComponents, inAtValue=inAtValue)

def pasteShapeVectors(inTarget, inObj=None, inBlendShape=None, inComponents=None, inMap=None, inOpacity=1.0, inOldVectors=None, inAtValue=1.0, **kwargs):
    assert not VECTOR_CLIPBOARD is None, "Clipboard empty, please copy vectors first !"
    setShapeVectors(inTarget, inObj=inObj, inBlendShape=inBlendShape, inComponents=inComponents, inMap=inMap, inOpacity=inOpacity, inOldVectors=inOldVectors, inAtValue=inAtValue, inVectors=VECTOR_CLIPBOARD, **kwargs)

def scaleVectors(inTarget, inObj=None, inBlendShape=None, inComponents=None, inMap=None, inOpacity=1.0, inOldVectors=None, inAtValue=1.0, inScale=1.0, **kwargs):
    if not isinstance(inScale, Iterable):
        inScale = (inScale, inScale, inScale)

    inOldVectors = inOldVectors or getShapeVectors(inTarget, inObj=inObj, inBlendShape=inBlendShape, inAtValue=inAtValue)
    #Do scale
    scaledVectors = {index:tuple( (v * inScale[i] if i < 3 else v for i, v in enumerate(vector)) ) for index, vector in inOldVectors.items()}
    setShapeVectors(inTarget, inObj=inObj, inBlendShape=inBlendShape, inComponents=inComponents, inMap=inMap, inOpacity=inOpacity, inOldVectors=inOldVectors, inAtValue=inAtValue, inVectors=scaledVectors)

def rebuildShape(inTarget, inObj=None, inBlendShape=None, inComponents=None, inAtValue=1.0, **kwargs):
    if inBlendShape is None:
        
        if inObj is None:
            sel = mc.ls(sl=True)
            
            assert len(sel) > 0,"No object or blendShape given, lease select at least an object or a component !"
            
            if "." in sel[0]:
                inObj, selComp = sel[0].split(".")
            else:
                inObj = sel[0]

        inBlendShape = getBsNode(inObj)

    assert not inBlendShape is None, "Can't get blendShape from object " + inObj

    if isinstance(inTarget, basestring):
        inTarget = getBSIndexFromTarget(inBlendShape, inTarget)
        if inTarget == None:
            mc.error("Can't get index from target {0} on {1}".format(inTarget, inBlendShape))

    targets = mc.listConnections("{0}.inputTarget[0].inputTargetGroup[{1}].inputTargetItem[{2}].inputGeomTarget".format(inBlendShape, inTarget, targetValueToBSItemIndex(inAtValue)))

    newKwargs = {}
    if targets is None or len(targets) == 0:
        #Try to rebuild
        if inAtValue < 1.0:
            newKwargs["inbetweenWeight"]=inAtValue

        targets = mc.sculptTarget(inBlendShape, edit=True, regenerate=True, target=inTarget, **newKwargs)

    if targets is None:
        tkLogger.warning("Can't rebuild '{0}.{1}'".format(inBlendShape, getBSTargetFromIndex(inBlendShape, inTarget) + str(kwargs.get("inbetweenWeight", ""))))
        return
    
    target = targets[0]

    shapes = mc.listRelatives(target, shapes=True)
    for shape in shapes:
        mc.rename(shape, target + "Shape")

    targetRenamed = target

    if len(newKwargs) > 0:
        targetRenamed = getBSTargetFromIndex(inBlendShape, inTarget) + "__" + str(inAtValue).replace(".","_")
    
    if not "__" in targetRenamed:
        transformName = inObj
        if mc.nodeType(transformName) != "transform":
            transformName =  mc.listRelatives(inObj, parent=True)[0]

        targetRenamed = transformName.split(":")[-1] + "__" + target

    if target != targetRenamed:
        target = mc.rename(target, targetRenamed)

    return [target]

NEGOFFSET = 0.0
VECTORJOINTS = ["shapeX", "shapeY", "shapeZ"]
def skinFromShapeVectors(inObject, inDestObject=None, inVectors=None, inShapeTarget=None, inBlendShape=None, inAtValue=1.0, inJoints=VECTORJOINTS):
    global NEGOFFSET
    NEGOFFSET = 0.0

    procName = "SkinFromShape ({},{})".format(getBSTargetFromIndex(inBlendShape, inShapeTarget), inAtValue)

    assert not (inVectors is None and inShapeTarget is None), "Please provide a Shape target or Vectors !"

    inVectors = inVectors or getShapeVectors(inShapeTarget, inObj=inObject, inBlendShape=inBlendShape, inAtValue=inAtValue)

    for vecValues in inVectors.values():
        for vecValue in vecValues:
            inverseVecValue = vecValue * -1.0
            if inverseVecValue > NEGOFFSET:
                NEGOFFSET = inverseVecValue

    nVerts = mc.polyEvaluate(inObject, vertex=True)
    
    #Build skin values from vectors
    values = []
    for jointIndex in range(len(inJoints)):
        for vertIndex in range(nVerts):
            values.append((inVectors.get(vertIndex, [0.0, 0.0, 0.0])[jointIndex] + NEGOFFSET) * 100.0)
    
    #Check if joints exist and create them if needed
    for vectorJoint in inJoints:
        if not mc.objExists(vectorJoint):
            mc.select(clear=True)
            mc.joint(name=vectorJoint)

    if inDestObject is None:
        inDestObject = inObject
    elif not mc.objExists(inDestObject):
        inDestObject = duplicateAndClean(inObject, inTargetName=inDestObject, inMuteDeformers=True)

    #Apply the resulting skin
    tkc.setWeights(pc.PyNode(inDestObject), inInfluences=inJoints, inValues=values, inMode=0, inOpacity=1.0, inNormalize=False)

    return inDestObject
    
def shapeVectorsFromSkinData(inObject, inWeights, inShapeTarget=None, inBlendShape=None, inAtValue=1.0, inShapeTargetName="newTarget", inNegativeOffset=None, inJoints=VECTORJOINTS):
    
    inBlendShape = inBlendShape or getBsNode(inObject)

    procName = "ShapesFromSkin ({},{})".format(getBSTargetFromIndex(inBlendShape, inShapeTarget), inAtValue)

    #Build vectors from skin values
    vectors = {}

    nVerts = mc.polyEvaluate(inObject, vertex=True)

    for vertIndex in range(nVerts):
        weights = [inWeights[(jointIndex * nVerts) + vertIndex] for jointIndex in range(len(inJoints))]
        if not tkc.listsBarelyEquals(weights, [NEGOFFSET, NEGOFFSET, NEGOFFSET]):
            vectors[vertIndex] = [(weights[0]/100.0) - NEGOFFSET, (weights[1]/100.0) - NEGOFFSET, (weights[2]/100.0) - NEGOFFSET, 1.0]

        if not 0 in vectors:
            vectors[0] = [0.0, 0.0, 0.0, 1.0]

    #Create the blendShape node if it does not exist
    if inBlendShape is None:
        inBlendShape = mc.blendShape(inObject)[0]

    #Create the shape target node if it does not exist
    if inShapeTarget is None or getBSTargetFromIndex(inBlendShape, inShapeTarget) is None:
        inShapeTarget = inShapeTarget or getFirstAvailableIndex(inBlendShape) or 0

        renamings = {}
        if mc.objExists(inShapeTargetName):
            renamings[inShapeTargetName] = mc.rename(inShapeTargetName, inShapeTargetName + "_TMP")

        dupe = duplicateAndClean(renamings.get(inObject, inObject), inTargetName=inShapeTargetName, inMuteDeformers=True)
        if inAtValue != 1.0:
            mc.blendShape( inBlendShape, edit=True, ib=True, t=(renamings.get(inObject, inObject), inShapeTarget, dupe, inAtValue))
        else:
            mc.blendShape( inBlendShape, edit=True, t=(renamings.get(inObject, inObject), inShapeTarget, dupe, 1.0))
        mc.delete(dupe)

        for origName, newName in renamings.items():
            mc.rename(newName, origName)

    #Set the vectors
    setShapeVectors(inShapeTarget, inObj=inObject, inBlendShape=inBlendShape, inAtValue=inAtValue, inVectors=vectors)

def copyBlendShapes(inSource, inDest, inSurfaceAssociation=tkc.SurfaceAssociations.uvSpace, inSmooth=0, inClean=True):
    """
    inDest, inSource = mc.ls(sl=True)

    copyBlendShapes(inSource, inDest, inSurfaceAssociation=tkc.SurfaceAssociations.uvSpace, inSmooth=2)#closestPoint/uvSpace
    """

    global NEGOFFSET
    NEGOFFSET = 0.0

    bsNode = getBsNode(inSource)
    destBsNode = mc.blendShape(inDest, name=bsNode.replace(inSource, inDest))[0]

    targetIndices = getBSTargets(bsNode, asIndices=True, includeInBetweens=True)

    shapeTargets = []
    pb = tkc.TimedProgressBar(len(targetIndices), "Copying {0} targets from {1} to {2}".format(len(targetIndices), inSource, inDest))
    for targetIndex, atValue in targetIndices:
        targetName = getBSTargetFromIndex(bsNode, targetIndex).replace(tkc.stripNamespace(inSource), tkc.stripNamespace(inDest))
        values = getShapeVectors(targetIndex, inObj=inSource, inBlendShape=bsNode, inAtValue=atValue)

        shapeTargets.append(skinFromShapeVectors(inSource, inDestObject=targetName, inVectors=values))

        destNode = pc.PyNode(inDest)
        targetNode = pc.PyNode(targetName)
        
        skinCluster = tkc.getSkinCluster(targetNode)
        skinCluster.envelope.set(0.0)
        
        tkc.gator([destNode], targetNode, inNormalize=False, inSurfaceAssociation=inSurfaceAssociation, InfluenceAssociation=[tkc.InfluenceAssociations.label, tkc.InfluenceAssociations.oneToOne])

        if inSmooth > 0:
            wapi.smooth(inDest, inSmooth)

        weights = tkc.getWeights(destNode)
        #remove temp skin
        tkc.setWeights(destNode)

        shapeVectorsFromSkinData(inDest, weights, inShapeTarget=targetIndex, inAtValue=atValue, inShapeTargetName=targetName)

        if pb.isCancelled():
            break

        pb.step()

    if inClean:
        #Joints
        for vectorJoint in VECTORJOINTS:
            if mc.objExists(vectorJoint):
                mc.delete(vectorJoint)

        #Shape targets
        if len(shapeTargets) > 0:
            mc.delete(shapeTargets)

    pb.endProgress()

def getShapeEditorSelection(includeInBetweens=False):
    """ returns all the paths of a shape editor selection : (blendShape node [string], target index [int], target item [float] (value for the target)
        A selected blendShape node means all its targets are selected
        A selected target means all its items are selected (if "includeInBetweens" is True)
    """
    selBsNodes = mel.eval("getShapeEditorTreeviewSelection(1)")
    selBsTargets = mel.eval("getShapeEditorTreeviewSelection(4)")
    selBsIBs = mel.eval("getShapeEditorTreeviewSelection(6)")

    items = []
    
    if selBsNodes is None:#Shape editor not even existing
        return items
    
    for selBsNode in selBsNodes:
        attrs = mc.listAttr("{0}.weight".format(selBsNode), multi=True)
        
        for attr in attrs:
            index = getBSIndexFromTarget(selBsNode, attr)
            if index == None:
                tkLogger.warning("Can't get index from target {0} on {1}".format(attr, selBsNode))
                continue
            selBsTargets.append(selBsNode + "." + str(index))
    
    for selBsTarget in selBsTargets:
        bs, target = selBsTarget.split(".")
        items.append( (bs, int(target), 1.0) )
        
        if includeInBetweens:
            attrs = mc.listAttr(bs +".inputTarget[0].inputTargetGroup[{0}].inputTargetItem".format(target), multi=True)
            for attr in attrs:
                matchObj = TARGETITEM_REG.match(attr)
                if matchObj and matchObj.groups(0)[0] != "6000":#this would be the value at 1.0, already added
                    selBsIBs.append(bs + "." + target + "." + matchObj.groups(0)[0])
    
    for selBsIB in selBsIBs:
        bs, target, itemIndex = selBsIB.split(".")
        items.append( (bs, int(target), bSItemIndexToTargetValue(int(itemIndex))) )

    return list(set(items))


def doShapeAction(inCallable, includeInBetweens=False, inOpacity=1.0, inCareAboutSelection=True, **kwargs):
    start_time = time.time()

    shapeSel = getShapeEditorSelection(includeInBetweens)
    shapeSelLength = len(shapeSel)

    if shapeSelLength == 0:
        tkLogger.warning("Please select at least a shape from the Shape Editor !")
        return

    inObj = None
    inComponents = None
    inMap = None

    if inCareAboutSelection:
        richSel = tkc.getSoftSelections()

        if len(richSel) > 0:
            inObj, selComps = richSel[0]

            if not selComps is None:
                inComponents = list(selComps.keys())
                inMap = list(selComps.values())

            if inComponents is None:
                inComponents = range(mc.polyEvaluate(inObj, vertex=True))
            
            if inMap is None:
                inMap = [1.0 for i in inComponents]

    gMainProgressBar = mel.eval('$tmp = $gMainProgressBar')

    mc.progressBar( gMainProgressBar,
    edit=True,
    beginProgress=True,
    isInterruptable=True,
    status="Executing '{0}' on {1} targets".format(inCallable.__name__, shapeSelLength),
    maxValue=shapeSelLength)

    outputs = []
    warnings = []
    shapeObjs_Data = {}

    for bsNode, bsTarget, targetItem in shapeSel:
        shapeObj = mc.deformer(bsNode, query=True, geometry=True)[0]
        consistentSelection = shapeObj == inObj

        if inCareAboutSelection and not consistentSelection:
            warnings.append("Selected object/components do not match with Shape Editor selection ({0} != {1}), objects selection ignored !".format(inObj, shapeObj))
            
            if not shapeObj in shapeObjs_Data:
                inComponents = range(mc.polyEvaluate(shapeObj, vertex=True))
                shapeObjs_Data[shapeObj] = (inComponents, [1.0 for i in inComponents])

            inComponents, inMap = shapeObjs_Data[shapeObj]

        objects = inCallable(bsTarget, inObj=shapeObj, inBlendShape=bsNode, inComponents=inComponents, inMap=inMap, inOpacity=inOpacity,  inAtValue=targetItem, **kwargs)

        if not objects is None:
            outputs.extend(objects)

        if mc.progressBar(gMainProgressBar, query=True, isCancelled=True ):
            tkLogger.warning(inCallable.__name__ + " cancelled by user")
            break
        mc.progressBar(gMainProgressBar, edit=True, step=1)

    mc.progressBar(gMainProgressBar, edit=True, endProgress=True)

    tkLogger.debug("{0} performed on {1} targets in {2:.2f} seconds".format(inCallable.__name__, shapeSelLength, time.time() - start_time))

    if len(outputs) > 0:
        mc.select(outputs)

    if len(warnings) > 0:
        tkLogger.warning("\n".join(warnings))

    return outputs


OPACITYNAME = 'tkShapeToolsOpacity'
UINAME = 'tkShapeToolsWindow'
FACTORNAME = 'tkShapeToolsFactor'
VECTORNAME = 'tkShapeToolsVector'
HOMOTHETICNAME = 'tkShapeToolsHomothetic'

def doCopyShapeVector(*args):
    doShapeAction(copyShapeVector, False) 
    
def doPasteShapeVectors(*args):
    doShapeAction(pasteShapeVectors, False, inOpacity=mc.floatSliderGrp(OPACITYNAME, query=True, value=True))

def doScaleVectors(*args):
    doShapeAction(scaleVectors, True, inOpacity=mc.floatSliderGrp(OPACITYNAME, query=True, value=True), inScale=(
        mc.floatFieldGrp(FACTORNAME, query=True, value1=True),
        mc.floatFieldGrp(FACTORNAME, query=True, value2=True),
        mc.floatFieldGrp(FACTORNAME, query=True, value3=True),
         )
    )

def doSetVectors(*args):
    doShapeAction(setShapeVectors, False, inOpacity=mc.floatSliderGrp(OPACITYNAME, query=True, value=True), inVectors=(
        mc.floatFieldGrp(VECTORNAME, query=True, value1=True),
        mc.floatFieldGrp(VECTORNAME, query=True, value2=True),
        mc.floatFieldGrp(VECTORNAME, query=True, value3=True),
        1.0,
         )
    )

def doRebuild(*args):
    doShapeAction(rebuildShape, True, inCareAboutSelection=False)

def doOpenShapeEd(*args):
    mel.eval("ShapeEditor")

def homotheticChanged(*args):
    check = mc.checkBox(HOMOTHETICNAME, query=True, value=True)

    if check:
        value = mc.floatFieldGrp(FACTORNAME, query=True, value1=True)
        mc.floatFieldGrp(FACTORNAME, edit=True, enable2=False, enable3=False, value2=value, value3=value)
    else:
        mc.floatFieldGrp(FACTORNAME, edit=True, enable2=True, enable3=True)

def factorChanged(*args):
    if mc.checkBox(HOMOTHETICNAME, query=True, value=True):
        value = args[0]
        mc.floatFieldGrp(FACTORNAME, edit=True, value2=value, value3=value)

def showShapeTools():
    if (pc.window(UINAME, q=True, exists=True)):
        pc.deleteUI(UINAME)

    window = mc.window(UINAME, title='tkShapeTools')

    mc.columnLayout(adjustableColumn=True)

    mc.floatSliderGrp(OPACITYNAME, label='Opacity', field=True, minValue=0.001, maxValue=1.0, value=1.0)

    mc.frameLayout(label="Copy/Paste/Average", collapsable=True)
    mc.rowLayout(numberOfColumns=2)
    mc.button(label='Copy', command=doCopyShapeVector)
    mc.button(label='Paste', command=doPasteShapeVectors)
    mc.setParent(upLevel=True)
    mc.setParent(upLevel=True)

    mc.frameLayout(label="Scale", collapsable=True)
    mc.rowLayout(numberOfColumns=3, adjustableColumn=2 )
    mc.button(label='Scale', command=doScaleVectors)
    mc.checkBox(HOMOTHETICNAME, label='Homothetic', value=True, cc=homotheticChanged)
    mc.floatFieldGrp(FACTORNAME, label='Factor', numberOfFields=3, value1=1.0, value2=1.0, value3=1.0, enable2=False, enable3=False, precision=4, cc=factorChanged )
    mc.setParent(upLevel=True)
    mc.setParent(upLevel=True)

    mc.frameLayout(label="Set value", collapsable=True)
    mc.rowLayout(numberOfColumns=2, adjustableColumn=2)
    mc.button(label='Set', command=doSetVectors)
    mc.floatFieldGrp(VECTORNAME, label='Vector', numberOfFields=3, value1=0.0, value2=0.0, value3=0.0, precision=4)
    mc.setParent(upLevel=True)
    mc.setParent(upLevel=True)

    mc.frameLayout(label="Misc.", collapsable=True)
    mc.rowLayout(numberOfColumns=2, adjustableColumn=2)
    mc.button(label='Rebuild target(s)', command=doRebuild)
    mc.button(label='Open Shape Editor', command=doOpenShapeEd)
    mc.setParent(upLevel=True)
    mc.setParent(upLevel=True)

    mc.showWindow( window )