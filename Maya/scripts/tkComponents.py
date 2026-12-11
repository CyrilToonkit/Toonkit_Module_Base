import re

import maya.cmds as mc
import maya.api.OpenMaya as om
import maya.mel as mel

import tkMayaCore as tkc
import TkApi.maya_api as tkapi

class COMPTYPE:
    vertex = 0
    edge = 10
    face = 20
    uv = 30

def getComponentTag(componentType):
    if componentType == COMPTYPE.face:
        return "f"

    if componentType == COMPTYPE.vertex:
        return "vtx"
    
    if componentType == COMPTYPE.edge:
        return "e"

    if componentType == COMPTYPE.edge:
        return "map"

def getComponentMask(componentType):
    if componentType == COMPTYPE.face:
        return "Facet"

    if componentType == COMPTYPE.vertex:
        return "Point"
    
    if componentType == COMPTYPE.edge:
        return "Line"

    if componentType == COMPTYPE.edge:
        return "ParmPoint"

def getSelectedComponents():
    richSel = tkc.getSoftSelections()

    if len(richSel) == 0:
        return richSel

    return [index for index, opacity in richSel[0][1].items() if opacity >= 1.0]

def selectComponents(objects, indices, componentType=COMPTYPE.vertex, setMask=True):
    selection = []
    compTag = getComponentTag(componentType)
    for object in objects:
        selection.extend(["{0}.{1}[{2}]".format(object, compTag, index) for index in indices])

    mc.select(objects)
    if setMask:
        mc.selectMode(component=True)
        mel.eval("setComponentPickMask \""+getComponentMask(componentType)+"\" true;")
    mc.select(selection)

def selectClosestComponents(positions, mesh=None, componentType=COMPTYPE.vertex, returnIndices=False, setMask=True):
    #create an MFnMesh for the selected mesh
    mesh = mesh or mc.ls(sl = True)[-1]
    selection_list = om.MSelectionList()
    selection_list.add(mesh)

    obj= om.MObject()
    dpath= om.MDagPath()
    dpath= selection_list.getDagPath(0)
    mFnMesh=om.MFnMesh(dpath)
    
    #calculate closest points
    results = []
    for position in positions:
        point = om.MPoint(position)
        point, polygonId = mFnMesh.getClosestPoint(point, om.MSpace.kWorld)
        
        compId = polygonId
        if componentType == COMPTYPE.vertex:
            vertices = mFnMesh.getPolygonVertices(polygonId)
            #TODO : get the real closest
            compId = vertices[0]

        results.append(compId)
    
    if returnIndices:
        return results
    
    selectComponents([mesh], results, componentType, setMask=setMask)

#TODO growComponents does not work with multiple indices !
def growComponents(componentIds,  mesh=None, componentType=COMPTYPE.vertex, iterations=1, radius=None, refPoints=None, returnIndices=False, setMask=True):
    #create an MFnMesh for the selected mesh
    mesh = mesh or mc.ls(sl = True)[-1]
    selection_list = om.MSelectionList()
    selection_list.add(mesh)

    obj= om.MObject()
    dpath= om.MDagPath()
    dpath= selection_list.getDagPath(0)
    mFnMesh=om.MFnMesh(dpath)


    refPoints = refPoints or []

    newIndices = componentIds[:]
    allGrowIds = componentIds[:]
    
    thisIterations = 0
    while(thisIterations < 10000):
        thisIterations += 1
        
        #print("thisIterations",thisIterations)
        
        if len(newIndices) == 0:
            break
        
        #Create the vertex iterator from "newIndices"
        vtxComponent = om.MFnSingleIndexedComponent()
        vtxComponent.create(om.MFn.kMeshVertComponent)
    
        for componentId in newIndices:
            vtxComponent.addElement(componentId)
    
        selVtxsIt = om.MItMeshVertex(dpath, vtxComponent.object())

        newIndices = []

        #Iterate over given indices and find neighboors
        while not selVtxsIt.isDone():
            growIndices = selVtxsIt.getConnectedVertices()

            #print("getConnectedVertices",selVtxsIt.index(), growIndices)
            #print("allGrowIds",allGrowIds)
            
            newGrowth = [growIndex for growIndex in growIndices if not growIndex in allGrowIds]
            
            if not radius is None:
                thisRefPoint = om.MPoint(refPoints[0]) if len(refPoints) > 0 else om.MPoint([0,0,0])
                newGrowth = [growIndex for growIndex in newGrowth if thisRefPoint.distanceTo(mFnMesh.getPoint(growIndex, om.MSpace.kWorld)) <= radius]
                
            newIndices.extend(newGrowth)
            allGrowIds.extend(newGrowth)
            
            #print("newIndices",newIndices)
            
            selVtxsIt.next()

        if radius is None and thisIterations >= iterations:
            break

    if returnIndices:
        return allGrowIds
    
    selectComponents([mesh], allGrowIds, componentType, setMask=setMask)

#TODO growComponents does not work with multiple indices !
def selectClosestComponentsWithinRadius(positions, mesh=None, componentType=COMPTYPE.vertex, radius=1.0, refPoints=None, returnIndices=False, setMask=True):
    """_summary_

    Args:
        positions (_type_): _description_
        mesh (_type_, optional): _description_. Defaults to None.
        componentType (_type_, optional): _description_. Defaults to COMPTYPE.vertex.
        radius (float, optional): _description_. Defaults to 1.0.
        refPoints (_type_, optional): _description_. Defaults to None.
        returnIndices (bool, optional): _description_. Defaults to False.
        setMask (bool, optional): _description_. Defaults to True.

    Returns:
        _type_: _description_

    sel = mc.ls(sl=True)
    transforms = sel[0:-1]
    mesh = sel[-1]

    positions = []
    for transform in transforms:
        mat = mc.getAttr(transform + ".worldMatrix[0]")
        positions.append([mat[-4], mat[-3], mat[-2]])

    growIndices = selectClosestComponentsWithinRadius(positions,  mesh=mesh, componentType=COMPTYPE.vertex, radius=min(11, mc.getAttr(transforms[0] + ".scaleX") * 29), refPoints=[mc.xform(transforms[0], query=True, translation=True, worldSpace=True)], returnIndices=False, setMask=False)
    mc.softSelect(softSelectEnabled=True,softSelectDistance=min(4.5, mc.getAttr(transforms[0] + ".scaleX") * 15),ssc='0,1,0,1,0,1,0,1,1',softSelectFalloff=0)
    """
    
    indices = selectClosestComponents(positions, mesh, returnIndices=True)
    return growComponents(indices,  mesh=mesh, componentType=COMPTYPE.vertex, iterations=3, radius=radius, refPoints=refPoints, returnIndices=returnIndices, setMask=setMask)

def spherify(inObj, inRadius=1.0, inRadiusIsAbsolute=False, inPivot=None, inPivotIsAbsolute=False):
    MANAGED_TYPES = ["mesh"]
    
    nodeType = mc.nodeType(inObj)
    
    transform = None
    
    if nodeType != "mesh":
        if nodeType == "transform":
            shapes = mc.listRelatives(inObj, shapes=True)
            if len(shapes) > 0:
                transform = inObj
                inObj = shapes[0]
                nodeType = mc.nodeType(inObj)

    assert nodeType in MANAGED_TYPES, "Unsuported type : {0} (managed types : {1})".format(nodeType, MANAGED_TYPES)
                
    if transform is None:
        transform = mc.listRelatives(inObj, parent=True)[0]
        
    transformNode = tkapi.get_api_nodes([transform])[0]
    shapeNode = tkapi.get_api_nodes([inObj])[0]
    
    pointPos = om.MFnMesh(shapeNode).getFloatPoints(om.MSpace.kObject)
    centerPoint = om.MFloatPoint()

    #Get the average radius
    radiuses = [point.distanceTo(centerPoint) for point in pointPos]
    radiusesTotal = 0
    for radius in radiuses:
        radiusesTotal += radius 
    
    radius = radiusesTotal / len(pointPos)

    #Spherify
    newPoints = om.MPointArray()
    for i, point in enumerate(pointPos):
        newPoints.append(point * (radius / radiuses[i]))
        
    om.MFnMesh(shapeNode).setPoints(newPoints, om.MSpace.kObject)

INDICES_REG = re.compile(".+\[(.+)\]")

def indicesFromSelectString(inSelectStrings):
    indices = []
    
    for inSelectString in inSelectStrings:
        matchObj = INDICES_REG.match(inSelectString)
        currentIndices = matchObj.groups()[0]
        
        if ":" in currentIndices:
            startIndex, endIndex = currentIndices.split(":")
            indices.extend(range(int(startIndex), int(endIndex)+1))
        else:
            indices.append(int(currentIndices))
            
    return indices

def selectStringFromIndices(inObj, inIndices, inComponentType="f"):
    return [inObj + "." + inComponentType + "[" + str(index) + "]" for index in inIndices]

def findShells(inMesh, asVertices=True):
    shells = []
    
    numFaces = mc.polyEvaluate(inMesh, face=True)
    sortedIndices = []
    
    for i in range(numFaces):
        if i in sortedIndices:
            continue

        #New Shell
        shellSelection = mc.polySelect(inMesh, asSelectString=True, extendToShell=i, noSelection=True)
        indices = indicesFromSelectString(shellSelection)

        sortedIndices.extend(indices)
        
        if asVertices:
            shells.append(indicesFromSelectString(mc.polyListComponentConversion(shellSelection, fromFace=True, toVertex=True)))
        else:
            shells.append(indices)

    return shells

def getPolyVertices(inObj):
    numFaces = mc.polyEvaluate(face=True)
    polyVertices = {}
    
    for i in range(numFaces):
        polyVertices[i] = indicesFromSelectString(mc.polyListComponentConversion("{}.f[{}]".format(inObj, i), fromFace=True, toVertex=True))

    return polyVertices

@tkc.argValidator(tkc.argDoctor(0, inTypes="transform.mesh", inUseSel=True, inMessage="Please select a mesh transform !"))
def simplifyByShells(inObj=None, inVolumeFactor=0.005, inOverallFactor=1.0):
    polyShells = findShells(inObj, False)
    #print("polyShells",polyShells)
    pointPos = tkapi.getPointPositions(inObj)
    polyVertices = getPolyVertices(inObj)
    
    bbox = mc.xform(inObj+".vtx[*]", bb=True, q=True, os=True)
    #print("bbox",bbox)
    volume = (bbox[3] - bbox[0]) * (bbox[4] - bbox[1]) * (bbox[5] - bbox[2])
    #print("volume",volume)
    
    shell_volumes = []
    
    for i, indices in enumerate(polyShells):
        vertIndices = []
        for polyIndex in indices:
            vertIndices.extend(polyVertices[polyIndex])
        vertIndices = list(set(vertIndices))
        
        sbbox = mc.xform(selectStringFromIndices(inObj, vertIndices, inComponentType="vtx"), bb=True, q=True, os=True)
        shell_volumes.append( (i, (sbbox[3] - sbbox[0]) * (sbbox[4] - sbbox[1]) * (sbbox[5] - sbbox[2]) ) )
    
    shell_volumes.sort(key = lambda x: x[1])
    
    uselessShells = []
    
    for shellIndex, shellVolume in shell_volumes:
       if (shellVolume / volume) < inVolumeFactor:
           uselessShells.append(shellIndex)

    uselessPolys = []
    for shellIndex in uselessShells:
        uselessPolys.extend(polyShells[shellIndex])
    
    uselessPolys = list(set(uselessPolys))

    mc.select(selectStringFromIndices(inObj, uselessPolys))
    