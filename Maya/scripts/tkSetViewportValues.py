"""
Convenience module for setting display-related preferences in Maya, with a return of the previous values to be able to revert to the original values easily.
Contains wrappers for modelEditor command (=viewport), hardware rendering (=viewport renderer) attributes, HUD command and camera attributes,
so that they work the same.
Also exposes default values for all the interesting settings, and convenience methods to compare current values against defaults
"""
from functools import partial

import maya.cmds as cmds
import maya.mel as mel
import maya.OpenMaya as om

MODEL_EDITOR_DEFAULTS = {
    # Shading
    "displayAppearance":"smoothShaded",#Possible values are "wireframe", "points", "boundingBox", "smoothShaded", "flatShaded"
    "useDefaultMaterial":False,
    "wireframeOnShaded":False,
    "xray":False,
    "jointXray":False,
    "activeComponentsXray":False,
    "backfaceCulling":False,
    "smoothWireframe":False,
    "displayTextures":False,
    # "fogging":False,#Appart from the activation (fogging), use hardwareRenderingGlobals to set fog settings 

    #Lighting
    "displayLights":"default",#Possible values are "selected", "active", "all", "default", "none"
    "twoSidedLighting":False,
    "shadows":False,

    # Show
    "controllers":True,
    "nurbsCurves":True,
    "nurbsSurfaces":True,
    "controlVertices":True,
    "hulls":True,
    "polymeshes":True,
    "subdivSurfaces":True,
    "planes":True,
    "lights":True,
    "cameras":True,
    "imagePlane":True,
    "joints":True,
    "ikHandles":True,
    "deformers":True,
    "dynamics":True,
    "particleInstancers":True,
    "fluids":True,
    "hairSystems":True,
    "follicles":True,
    "nCloths":True,
    "nParticles":True,
    "nRigids":True,
    "dynamicConstraints":True,
    "locators":True,   
    "dimensions":True,
    "pivots":True,
    "handles":True,
    "textures":True,
    "strokes":True,
    "motionTrails":True,
    "pluginShapes":True,
    "clipGhosts":True,
    "greasePencils":True,
    "manipulators":True,
    "grid":True,
    "headsUpDisplay":True,
    "holdOuts":True,
    "selectionHiliteDisplay":True,

    # Color space
    "viewTransformName":"ACES 1.0 SDR-video (sRGB)",
    "exposure":0.0,
    "gamma":1.0,
    #"useRGBImagePlane":False,#Obsolete 2022+

    # Advanced
    "ignorePanZoom":False,
    "lineWidth":1.0,
    "lowQualityLighting":False,
    "maxConstantTransparency":1.0,
    "maximumNumHardwareLights":True,
    "occlusionCulling":False,
    "sortTransparent":True,
    "stereoDrawMode":False,
    "textureAnisotropic":False,
    "textureCompression":False,
    "textureHilight":True,
    "textureMaxSize":32768,
    "textureSampling":2,#The argument can be either: 1 : means to perform point sample 2 : means to perform bilinear interpolation (default)
    "transpInShadows":False,
    #"transparencyAlgorithm":"frontAndBackCull",#The options are:1) "frontAndBackCull" : Two pass front and back culling technique.2) "perPolygonSort" : Draw transparent polygons in back-to-front order technique. transparency pptions 1) and 2) are supported by the hardware renderer. Options 1) is supported by the interactive modeling viewports. The default value is "frontAndBackCull". Conflicts with Hardware rendering setting, ommitted as it's pretty advanced setting...

    #"activeCustomEnvironment":string,
    #"activeCustomGeometry":string,
    #"activeCustomLighSet":string,
    #"activeCustomOverrideGeometry":string,
    #"activeCustomRenderer":string,
    #"activeOnly":False,
    #"activeShadingGraph":string,
    #"activeView":False,
    #"addObjects":string,
    #"addSelected":False,
    #"addSelectedObjects":False,
    #"allObjects":False,
    #"bufferMode":string,
    #"bumpResolution":[uint, uint],
    #"camera":string,
    #"cameraName":string,
    #"cameraSet":string,
    #"cameraSetup":False,
    #"capture":string,
    #"captureSequenceNumber":int,
    #"cmEnabled":False,
    #"colorMap":False,
    #"colorResolution":[uint, uint],
    #"control":True,
    #"cullingOverride":string,
    #"default":False,
    #"defineTemplate":string,
    #"docTag":string,
    #"editorChanged":script,
    #"exists":False,
    #"filter":string,
    #"filteredObjectList":False,
    #"fogColor":[float, float, float, float],
    #"fogDensity":float,
    #"fogEnd":float,
    #"fogMode":string,
    #"fogSource":string,
    #"fogStart":float,
    #"forceMainConnection":string,
    #"height":False,
    #"highlightConnection":string,
    #"interactive":False,
    #"interactiveBackFaceCull":False,
    #"interactiveDisableShadows":False,
    #"isFiltered":False,
    #"lockMainConnection":False,
    #"mainListConnection":string,
    #"modelPanel":string,
    #"noUndo":False,
    #"objectFilter":script,
    #"objectFilterList":script,
    #"objectFilterListUI":script,
    #"objectFilterShowInHUD":False,
    #"objectFilterUI":script,
    #"panel":string,
    #"parent":string,
    #"pluginObjects":[string, False],
    #"queryPluginObjects":string,
    #"removeSelected":False,
    #"rendererDeviceName":False,
    #"rendererList":False,
    #"rendererListUI":False,
    #"rendererName":string,
    #"rendererOverrideList":False,
    #"rendererOverrideListUI":False,
    #"rendererOverrideName":string,
    #"resetCustomCamera":False,
    #"sceneRenderFilter":string,
    #"selectionConnection":string,
    #"selectionHiliteDisplay":False,
    #"setSelected":False,
    #"shadingModel":0,
    #"smallObjectCulling":False,
    #"smallObjectThreshold":[-1],
    #"stateString":False,
    #"textureDisplay":"modulate",#Argument options are: "modulate" : multiply the destination and texture fragment "decal" : overwrite the destination with the texture fragment
    #"textureEnvironmentMap":False,
    #"textureMemoryUsed":False,
    #"toggleExposure":False,
    #"toggleGamma":False,
    #"unParent":False,
    #"unlockMainConnection":False,
    #"updateColorMode":False,
    #"updateMainConnection":False,
    #"useBaseRenderer":False,
    #"useColorIndex":False,
    #"useInteractiveMode":False,
    #"useReducedRenderer":False,
    #"useTemplate":string,
    #"userNode":string,
    #"viewObjects":False,
    #"viewSelected":False,
    #"viewType":False,
    #"width":False,
    #"wireframeBackingStore":False,
}

HARDWARE_RENDERING_DEFAULTS = {
    #Performance
    "consolidateWorld":True,#bool|True (1)
    "hwInstancing":False,#bool|False ()
    "maxHardwareLights":8,#long|8.0 (8)
    "transparencyAlgorithm":0,#enum|Simple Object Sorting Weighted Average Depth Peeling (1)
    "transparencyQuality":0.33000001311302185,#float|0.330000013113 (0.33000001311302185)
    "transparentShadow":False,
    "alphaCutPrepass":True,

    #Maximum Texture Resolution Clamping
    "enableTextureMaxRes":True,#bool|False ()
    "textureMaxResMode":0,
    "textureMaxResolution":2048,#long|4096.0 (4096)

    #Bake Resolution sor Unsupported Texture Types
    "colorBakeResolution":64,#long|64.0 (64)
    "bumpBakeResolution":64,#long|64.0 (64)

    #Screen-space Ambient Occlusion
    "ssaoEnable":False,#bool|False ()
    "ssaoAmount":1.0,#float|1.0 (1)
    "ssaoRadius":16,#long|16.0 (16)
    "ssaoFilterRadius":16,#long|16.0 (16)
    "ssaoSamples":16,#enum|8=8 16=16 32=32 (16)
 
    #Hardware Fog
    # "hwFogFalloff":0,#enum|Linear Exponential Exponential squared ()
    # "hwFogDensity":0.10000000149011612,#float|0.10000000149 (0.10000000149011612)
    # "hwFogStart":0.0,#float|0.0 ()
    # "hwFogEnd":100.0,#float|100.0 (100)
    # "hwFogColorR":0.5,#float|0.5 (0.5)
    # "hwFogColorG":0.5,#float|0.5 (0.5)
    # "hwFogColorB":0.5,#float|0.5 (0.5)
    # "hwFogAlpha":1.0,#float|1.0 (1)

    #Motion Blur
    "motionBlurEnable":False,
    "motionBlurType":0,#enum|Transform ()
    "motionBlurSampleCount":8,#enum|4=4 8=8 16=16 32=32 (8)
    "motionBlurShutterOpenFraction":0.20000000298023224,#float|0.20000000298 (0.20000000298023224)

    "motionBlurAtlasSizeY":4,#long|4.0 (4)
    "motionBlurAtlasSizeX":8,#long|8.0 (8)
    "motionBlurCurved":False,#bool|False ()
    "motionBlurFadeAmount":0.5,#float|0.5 (0.5)
    "motionBlurFadeEmphasis":0.0,#float|0.0 ()
    "motionBlurFadeTintG":0.0,#float|0.0 ()
    "motionBlurFadeTintB":0.0,#float|0.0 ()
    "motionBlurFadeTintR":0.0,#float|0.0 ()
    "motionBlurFadeTintA":1.0,#float|1.0 (1)
    "motionBlurMultiframeChartSizeX":256,#long|256.0 (256)
    "motionBlurMultiframeChartSizeY":256,#long|256.0 (256)
    "motionBlurMultiframeEnable":False,#bool|False ()

    #Anti-aliasing
    "lineAAEnable":False,#bool|False ()
    "multiSampleEnable":False,#bool|False ()
    "multiSampleCount":8,#enum|1=1 2 4=4 8=8 16=16 (8)

    #Floating Point Render Target
    "floatingPointRTEnable":False,#bool|False ()
    "floatingPointRTFormat":1,#enum|R32G32B32A32_FLOAT=1 R32G32B32_FLOAT R16G16B16A16_FLOAT (1)

    #Extra Attributes
    "renderOverrideName":"",#|()

    #Other (most of them are ignored for now [11/03/2024 : Maya2022])
    #"lightingMode":1,#enum|Default All None Active Full Ambient (1) IGNORED ?
    #"renderMode":4,#enum|Wire Shaded Wire On Shaded Default Material Shaded And Textured Wire On Shaded And Textured Bounding Box (4) IGNORED ?
    #"singleSidedLighting":False,#bool|False () IGNORED ?

    #"xrayJointDisplay":False,#bool|False ()
    #"xrayMode":False,#bool|False ()

    #"bloomAmount":1.0,#float|1.0 (1)
    #"bloomEnable":False,#bool|False ()
    #"bloomFilterAux":0.0,#float|0.0 ()
    #"bloomFilterRadius":0.0,#float|0.0 ()
    #"bloomThreshold":0.0,#float|0.0 ()

    #"compressSharedVertexData":True,#bool|True (1)
    #"holdOutDetailMode":1,#enum|Per Object Hold-Out=1 All Object Hold-Out (1)
    #"holdOutMode":True,#bool|True (1)
    #"multiSampleQuality":0,#enum|0 ()

    #"frozen":False,#bool|False ()
    #"objectTypeFilterNameArray":|()
    #"bloomFilter":|()
    #"hwFogColor":float3|0.0 ()
    #"motionBlurAtlasSize":long2|0.0 ()
    #"motionBlurFadeFilter":|()
    #"motionBlurFadeTint":float3|0.0 ()
    #"motionBlurMultiframeChartSize":long2|0.0 ()
    #"ssaoFilter":|()
    #"vertexAnimationCache":0,#enum|Disable System Hardware ()
}

HUD_ELEMENTS_DEFAULTS = {
    #Animation details
    "HUDPlaybackSpeed":False,
    "HUDCurrentCharacter":False,
    "HUDIKSolverState":False,

    #Cache
    "HUDCacheState":False,
    "HUDResourceLimit":False,
    "HUDVP2ResourceLimit":False,

    #Camera names
    "HUDCameraNames":False,

    #Caps lock
    "HUDCapsLock":True,

    #Current Asset
    "HUDCurrentContainer":False,

    #Current frame
    "HUDCurrentFrame":False,

    #Evaluation
    "HUDEvaluation":False,
    "HUDEMState":False,
    "HUDGPUOverride":False,

    #Focal length
    "HUDFocalLength":False,

    #Frame rate
    "HUDFrameRate":False,

    #HIK Details
    "HUDHikKeyingMode":False,

    #Materials loading defaults
    "HUDLoadingMaterials":False,
    "HUDLoadingTextures":False,

    #Object details
    "HUDObjDetBackfaces":False,
    "HUDObjDetSmoothness":False,
    "HUDObjDetInstance":False,
    "HUDObjDetDispLayer":False,
    "HUDObjDetDistFromCam":False,
    "HUDObjDetNumSelObjs":False,

    #Origin axis ?

    #Particle Count
    "HUDParticleCount":False,
    
    #Poly Count
    "HUDPolyCountVerts":False,
    "HUDPolyCountEdges":False,
    "HUDPolyCountFaces":False,
    "HUDPolyCountTriangles":False,
    "HUDPolyCountUVs":False,

    #Scene Timecode
    "HUDSceneTimecode":False,

    #Select details
    "HUDSoftSelectState":False,

    #Symmetry
    "HUDSymmetry":True,

    #View Axis
    "HUDViewAxis":True,

    #ViewCube ?

    #Viewport Renderer
    "HUDViewportRenderer":False,

    #XGen Info
    "HUDXGenSplinesCount":False,
    "HUDXGenGPUMemory":False,

    "HUDXGenGroomingOn":False,
    "HUDXGenGroomingTool":False,

    #Not reachable via UI

    "HUDSubdLevel":False,
    "HUDSubdMode":False,
    "HUDWalkMode":False,
    #"HUDBlendShapeEdit":False, used directly by the related tool
    #"HUDActiveSculptMesh":False, used directly by the related tool
    #"HUD3DCutSewUVActiveMesh":False, used directly by the related tool

    "HUDBifrostParticleCount":False,
    "HUDBifrostVoxelCount":False,
    "HUDBifrostStepCount":False,
}

"""
        displayRGBColor background 0 0 0;
        displayPref -displayGradient 0;
"""

CAMERA_DEFAULTS = {
    "displayFilmGate" : False,
    "displayResolution" : False,
    "displayGateMask" : True,
    #"displayGateMaskColor" : [0.5, 0.5, 0.5],
    "displayFieldChart" : False,
    "displaySafeAction" : False,
    "displaySafeTitle" : False,
    "displayFilmPivot" : False,
    "displayFilmOrigin" : False,
    'filmFit': 0,
    "overscan" : 1.0,
    "panZoomEnabled": False,
}

MAYA_DISPLAYPREF_DEFAULTS = {

    "fm": 0,
    "sfs": 10

}

ALL_DEFAULTS = MODEL_EDITOR_DEFAULTS.copy()
ALL_DEFAULTS.update(HARDWARE_RENDERING_DEFAULTS)
ALL_DEFAULTS.update(HUD_ELEMENTS_DEFAULTS)
ALL_DEFAULTS.update(CAMERA_DEFAULTS)
ALL_DEFAULTS.update(MAYA_DISPLAYPREF_DEFAULTS)

def modelEditor(editorName, edit=False, query=True, **kwargs):
    if editorName is None:
        return

    if edit == query:
        query = not edit
    
    return cmds.modelEditor(editorName, edit=edit, query=query, **kwargs)

def displayPref(edit=False, query=True, **kwargs):

    cmds.undoInfo(openChunk=True)
    rslt = None

    rslt = cmds.displayPref(query=not edit, **kwargs)
    cmds.refresh()
    
    cmds.undoInfo(closeChunk=True)
    return rslt

def nodeAttrsCmdWrapper(inNode, *args, edit=False, query=True, **kwargs):
    """
    Wraps around getAttr and setAttr so that settings attributes values works like a edit/query command
    """
    cmds.undoInfo(openChunk=True)
    rslt = None

    if edit:
        for key, value in kwargs.items():
            try:
                cmds.setAttr(inNode + "." + key, value)
            except:
                pass
    else:
        for key in kwargs if len(args) == 0 else args:
            try:
                rslt = cmds.getAttr(inNode + "." + key)
                break
            except:
                pass

    cmds.undoInfo(closeChunk=True)
    return rslt

HRG = "hardwareRenderingGlobals"
def hardwareRenderingGlobals(edit=False, query=True, **kwargs):
    return nodeAttrsCmdWrapper(HRG, edit=edit, query=query, **kwargs)

def hudElements(edit=False, query=True, **kwargs):
    existingItems = cmds.headsUpDisplay(query=True, listHeadsUpDisplays=True)
    cmds.undoInfo(openChunk=True)
    rslt = None

    if edit:
        for key, value in kwargs.items():
            if key in existingItems:
                cmds.headsUpDisplay(key, edit=True, visible=value, labelFontSize="large", dataFontSize="large", blockSize="large")
    else:
        for key, value in kwargs.items():
            if key in existingItems:
                rslt = cmds.headsUpDisplay(key, query=True, visible=True) == 1
                break

    cmds.undoInfo(closeChunk=True)
    return rslt

def setCmdValues(inCommandCallable, inGetValuesOnly=False, **kwargs):
    oldValues = {}

    cmds.undoInfo(openChunk=True)
    try:
        validValues = {}
        for argName, value in kwargs.items():
            try:
                oldValue = inCommandCallable(query=True, **{argName:True})
                oldValues[argName] = oldValue
                nativeType = type(oldValues[argName])
                if(not inGetValuesOnly and type(value) != nativeType):
                    cmds.warning("{} : '{}' ({}) value type mismatch, '{}' expected !".format(argName, value, type(value).__name__, type(oldValues[argName]).__name__))
                    continue
                if value != oldValue:
                    validValues[argName] = value
            except Exception as e:
                print("EXP : " + str(e))

        #Actually set
        if(not inGetValuesOnly and len(validValues) > 0):
            inCommandCallable(edit=True, **validValues)
    except Exception as e:
        cmds.warning(str(e))
    finally:
        cmds.undoInfo(closeChunk=True)

    return oldValues

def setCmdsValues(inCallables, inDefaults, inForceDefaults=True, inGetValuesOnly=False, **kwargs):
    oldValues = {}
    cmds.undoInfo(openChunk=True)
    try:
        #reorganize kwargs
        argss = [{} for c in inCallables]

        for key, value in kwargs.items():
            for i, preset in enumerate(inDefaults):
                if key in preset:
                    argss[i][key] = value
                    continue

        for i, args in enumerate(argss):
            actualArgs = None
            if inForceDefaults:
                actualArgs = inDefaults[i].copy()
                actualArgs.update(args)
            else:
                actualArgs = args.copy()
            if len(actualArgs) > 0:
                theseOldValues = setCmdValues(inCallables[i], inGetValuesOnly=inGetValuesOnly, **actualArgs)
                oldValues.update(theseOldValues)

    except Exception as e:
        cmds.warning(str(e))
    finally:
        cmds.undoInfo(closeChunk=True)

    return oldValues

def getCurrentPreset(inDefaults=None):
    diffs = {}    
    inDefaults = inDefaults or [MODEL_EDITOR_DEFAULTS, HARDWARE_RENDERING_DEFAULTS, HUD_ELEMENTS_DEFAULTS]
    values = setViewportValues(inGetValuesOnly=True)

    for key, value in values.items():
        for defaults in inDefaults:
            if key in defaults:
                if value != defaults[key]:
                    diffs[key] = value
                break

    return diffs

def getPanelsFromCamera(inCamera):
    listPanel=[]
    for panelName in cmds.getPanel( type="modelPanel" ):
        if cmds.modelPanel( panelName, query=True, camera=True) == inCamera:
            listPanel.append( panelName )
    return listPanel

def getCameraScore(inCamera, inPatterns=["rendercam", "animcam", "camera"]):
    for i, pattern in enumerate(inPatterns):
        if pattern in inCamera:
            return i
    
    return len(inPatterns)

def getPanelAndCamera(inViewportPanel=None, inCamera=None):
    if not inCamera is None:
        if cmds.objExists(inCamera):
            nodeType = cmds.nodeType(inCamera)

            if nodeType == "transform":
                shapes = cmds.listRelatives(inCamera, shapes=True, noIntermediate=True)
                if len(shapes) > 0 and cmds.nodeType(shapes[0]) != "camera":
                    inCamera = None
            elif nodeType == "camera":
                inCamera = cmds.listRelatives(inCamera, parent=True)
        else:
            inCamera = None

    #If we're not in interactive, if we have a given camera make sure it's the only "renderable" one, get the only "renderable" one if not given
    if om.MGlobal.mayaState() != om.MGlobal.kInteractive:
        possibleCameras = [cmds.listRelatives(c, parent=True)[0] for c in cmds.ls(type="camera") if cmds.getAttr(c + ".renderable") == True]
        possibleCameras.sort(key=lambda cam: getCameraScore(cam))
        
        if inCamera is None:
            if len(possibleCameras) > 0:
                inCamera = possibleCameras[0]
        else:
            camIsRenderable = False
            for cam in possibleCameras:
                if inCamera == cam:
                    camIsRenderable = True
                else:
                    cmds.setAttr(cmds.listRelatives(cam, shapes=True)[0] + ".renderable", False)

            if not camIsRenderable:
                cmds.setAttr(cmds.listRelatives(inCamera, shapes=True)[0] + ".renderable", True)

        return [None, inCamera]

    if not inCamera is None:
        panels = getPanelsFromCamera(inCamera)
        
        if not inViewportPanel in panels:
            if len(panels) > 0:
                inViewportPanel = panels[0]
            else:
                if inViewportPanel is None or not inViewportPanel in cmds.getPanel( type="modelPanel" ):
                    inViewportPanel = cmds.playblast(activeEditor=True).split("|")[-1]
                cmds.modelPanel(inViewportPanel, e=True, cam=inCamera)
    else:
        if not inViewportPanel in cmds.getPanel( type="modelPanel" ):
            inViewportPanel = cmds.playblast(activeEditor=True).split("|")[-1]
        
        inCamera = cmds.modelPanel(inViewportPanel, q=True, cam=True)
        if cmds.nodeType(inCamera) == "camera":
             inCamera = cmds.listRelatives(inCamera, parent=True)

    return [inViewportPanel, inCamera]



def setViewportValues(inViewportPanel=None, inCamera=None, inForceDefaults=False, inGetValuesOnly=False, **kwargs):
    viewportPanel, camera = getPanelAndCamera(inViewportPanel, inCamera)
    
    return setCmdsValues(
            [partial(modelEditor, viewportPanel), hardwareRenderingGlobals   , hudElements, partial(nodeAttrsCmdWrapper, cmds.listRelatives(camera, shapes=True)[0]), displayPref],
            [MODEL_EDITOR_DEFAULTS         , HARDWARE_RENDERING_DEFAULTS,   HUD_ELEMENTS_DEFAULTS, CAMERA_DEFAULTS, MAYA_DISPLAYPREF_DEFAULTS],
            inForceDefaults=inForceDefaults, inGetValuesOnly=inGetValuesOnly, **kwargs)

#TODO Maybe presets should be exported jsons in a dedicated folder 
PRESETS = {
    "DEFAULT":{},
    "ASSETS":{
        
    },
    "ANIM":{
        'twoSidedLighting': True,

        'panZoomEnabled': True,
    },
    "PRES":{
        'displayTextures': True,
        'twoSidedLighting': True,
        'shadows': False,
        'grid': False,
        'ssaoEnable': True,
        'lineAAEnable': True,
        'multiSampleEnable': True,
        'multiSampleCount': 2,
        'floatingPointRTEnable': True,

        'filmFit': 3,
        "overscan" : 1.0,
        "displayFilmGate" : True,
        "displayResolution" : False,
        "displayGateMask" : True,

        'HUDCameraNames': True,
        'HUDFocalLength': True,

        'HUDCapsLock': False,
        'HUDSymmetry': False,
        'HUDViewAxis': False,
        
        "controllers":False,
        "nurbsCurves":False,
        "nurbsSurfaces":False,
        "controlVertices":False,
        "hulls":False,
        "polymeshes":True,
        "subdivSurfaces":False,
        "planes":False,
        "lights":False,
        "cameras":False,
        "imagePlane":True,
        "joints":False,
        "ikHandles":False,
        "deformers":False,
        "dynamics":False,
        "particleInstancers":False,
        "fluids":False,
        "hairSystems":False,
        "follicles":False,
        "nCloths":False,
        "nParticles":False,
        "nRigids":False,
        "dynamicConstraints":False,
        "locators":False,   
        "dimensions":False,
        "pivots":False,
        "handles":False,
        "textures":False,
        "strokes":False,
        "motionTrails":False,
        "pluginShapes":False,
        "clipGhosts":False,
        "greasePencils":False,
        "manipulators":False,
        "grid":False,
        "headsUpDisplay":True,
        "holdOuts":True,
        "selectionHiliteDisplay":False,

        'panZoomEnabled': False,

        "fm": 2,
        "sfs": 12
    }
}

def compareViewportValues(inDefaults=None, **kwargs):
    if inDefaults is None:
        inDefaults = ALL_DEFAULTS
    
    if len(kwargs) == 0:
        kwargs = setViewportValues(inGetValuesOnly=True)

    return { k[0] : kwargs[k[0]] for k in set(kwargs.items()) - set(inDefaults.items()) }

def setViewportPreset(inPresetName="DEFAULT",inViewportPanel=None, inForceDefaults=True):
    presetValues = PRESETS.get(inPresetName)

    if(presetValues is None):
        cmds.error("Viewport preset '{}' cannot be found".format(inPresetName))

    return setViewportValues(inViewportPanel=inViewportPanel, inForceDefaults=inForceDefaults, **presetValues)

class ViewportDisplayContext(object):
    """Simple context that set viewport values"""
    def __init__(self, displayPreset):
        super().__init__()
        self.preset=displayPreset
        self.oldValues=None

    def __enter__(self):
        if self.preset is None:
            return
        
        self.oldValues=setViewportPreset(self.preset)
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.oldValues is None:
            return

        setViewportValues(**self.oldValues)

#oldVals = setViewportPreset("PRES")
#Revert to old values
#setViewportValues(**oldVals)
#print(compareViewportValues())