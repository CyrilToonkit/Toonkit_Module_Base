import maya.cmds as mc
import maya.mel as mel

FBX_COMMON_PROPS = {
    'AdvOptGrp|AxisConvGrp|UpAxis': 'Y',#(POSSIBLE VALUES: "Y" "Z"  )
    'AdvOptGrp|FileFormat|Motion_Base|MotionASFSceneOwned': True,
    'AdvOptGrp|FileFormat|Motion_Base|MotionFrameCount': 0,
    'AdvOptGrp|FileFormat|Motion_Base|MotionFrameRate': 0.0,
    'AdvOptGrp|UI|GenerateLogData': True,
    'AdvOptGrp|UI|ShowWarningsManager': True,
    'AdvOptGrp|UnitsGrp|DynamicScaleConversion': True,
    'AdvOptGrp|UnitsGrp|UnitsSelector': 'Centimeters',#(POSSIBLE VALUES: "Millimeters" "Centimeters" "Decimeters" "Meters" "Kilometers" "Inches" "Feet" "Yards" "Miles"  )
    'IncludeGrp|Animation': True,
    'IncludeGrp|Animation|ConstraintsGrp|Constraint': True,
    'IncludeGrp|Animation|CurveFilter': False,
    'IncludeGrp|Animation|Deformation': True,
    'IncludeGrp|Animation|Deformation|Shape': True,
    'IncludeGrp|Animation|Deformation|Skins': True,
    'IncludeGrp|Animation|ExtraGrp|Quaternion': 'Resample As Euler Interpolation',#(POSSIBLE VALUES: "Retain Quaternion Interpolation" "Set As Euler Interpolation" "Resample As Euler Interpolation"  )
    'IncludeGrp|Audio': True,
    'IncludeGrp|CameraGrp|Camera': True,
    'IncludeGrp|Geometry|BlindData': True,
    'IncludeGrp|LightGrp|Light': True,
    'PlugInGrp|PlugInUIHeight': 500,
    'PlugInGrp|PlugInUIWidth': 500,
    'PlugInGrp|PlugInUIXpos': 100,
    'PlugInGrp|PlugInUIYpos': 100,
    'PlugInGrp|UILIndex': 'ENU',#(POSSIBLE VALUES: "ENU" "DEU" "FRA" "JPN" "KOR" "CHS" "PTB"  )
}

FBX_IMPORT_PROPS = {
    'AdvOptGrp|AxisConvGrp|AxisConversion': False,
    'AdvOptGrp|Dxf|ObjectDerivation': 'By layer',#(POSSIBLE VALUES: "By layer" "By entity" "By block"  )
    'AdvOptGrp|Dxf|ReferenceNode': True,
    'AdvOptGrp|Dxf|WeldVertices': True,
    'AdvOptGrp|FileFormat|Acclaim_AMC|MotionBaseRInPrerotation': True,
    'AdvOptGrp|FileFormat|Acclaim_AMC|MotionBaseTInOffset': True,
    'AdvOptGrp|FileFormat|Acclaim_AMC|MotionCreateReferenceNode': True,
    'AdvOptGrp|FileFormat|Acclaim_AMC|MotionDummyNodes': True,
    'AdvOptGrp|FileFormat|Acclaim_AMC|MotionLimits': True,
    'AdvOptGrp|FileFormat|Acclaim_ASF|MotionBaseRInPrerotation': True,
    'AdvOptGrp|FileFormat|Acclaim_ASF|MotionBaseTInOffset': True,
    'AdvOptGrp|FileFormat|Acclaim_ASF|MotionCreateReferenceNode': True,
    'AdvOptGrp|FileFormat|Acclaim_ASF|MotionDummyNodes': True,
    'AdvOptGrp|FileFormat|Acclaim_ASF|MotionLimits': True,
    'AdvOptGrp|FileFormat|Biovision_BVH|MotionCreateReferenceNode': True,
    'AdvOptGrp|FileFormat|Max_3ds|AmbientLight': True,
    'AdvOptGrp|FileFormat|Max_3ds|Animation': True,
    'AdvOptGrp|FileFormat|Max_3ds|Camera': True,
    'AdvOptGrp|FileFormat|Max_3ds|Filter': True,
    'AdvOptGrp|FileFormat|Max_3ds|Light': True,
    'AdvOptGrp|FileFormat|Max_3ds|Material': True,
    'AdvOptGrp|FileFormat|Max_3ds|Mesh': True,
    'AdvOptGrp|FileFormat|Max_3ds|ReferenceNode': True,
    'AdvOptGrp|FileFormat|Max_3ds|Rescaling': True,
    'AdvOptGrp|FileFormat|Max_3ds|Smoothgroup': True,
    'AdvOptGrp|FileFormat|Max_3ds|Texture': True,
    'AdvOptGrp|FileFormat|MotionAnalysis_HTR|MotionBaseRInPrerotation': True,
    'AdvOptGrp|FileFormat|MotionAnalysis_HTR|MotionBaseTInOffset': True,
    'AdvOptGrp|FileFormat|MotionAnalysis_HTR|MotionCreateReferenceNode': True,
    'AdvOptGrp|FileFormat|Motion_Base|MotionActorPrefix': True,
    'AdvOptGrp|FileFormat|Motion_Base|MotionAsOpticalSegments': True,
    'AdvOptGrp|FileFormat|Motion_Base|MotionExactZeroAsOccluded': True,
    'AdvOptGrp|FileFormat|Motion_Base|MotionRenameDuplicateNames': True,
    'AdvOptGrp|FileFormat|Motion_Base|MotionSetOccludedToLastValidPos': True,
    'AdvOptGrp|FileFormat|Motion_Base|MotionUpAxisUsedInFile': 3,
    'AdvOptGrp|FileFormat|Obj|ReferenceNode': True,
    'AdvOptGrp|Performance|RemoveBadPolysFromMesh': True,
    'IncludeGrp|Animation|ConstraintsGrp|CharacterType': 'HumanIK',#(POSSIBLE VALUES: "None" "HumanIK"  )
    'IncludeGrp|Animation|Deformation|ForceWeightNormalize': False,
    'IncludeGrp|Animation|ExtraGrp|BakeAnimationLayers': True,
    'IncludeGrp|Animation|ExtraGrp|DeformNullsAsJoints': True,
    'IncludeGrp|Animation|ExtraGrp|Markers': False,
    'IncludeGrp|Animation|ExtraGrp|NullsToPivot': True,
    'IncludeGrp|Animation|ExtraGrp|PointCache': True,
    'IncludeGrp|Animation|ExtraGrp|ProtectDrivenKeys': False,
    'IncludeGrp|Animation|ExtraGrp|Take': 'No Animation',#(POSSIBLE VALUES: "No Animation"  )
    'IncludeGrp|Animation|ExtraGrp|TimeLine': False,
    'IncludeGrp|Animation|SamplingPanel|CurveFilterSamplingRate': 30.0,
    'IncludeGrp|Animation|SamplingPanel|SamplingRateSelector': 'Scene',#(POSSIBLE VALUES: "Scene" "File" "Custom"  )
    'IncludeGrp|Geometry|HardEdges': False,
    'IncludeGrp|Geometry|UnlockNormals': False,
    'IncludeGrp|MergeMode': 'Add and update animation',#(POSSIBLE VALUES: "Add" "Add and update animation" "Update animation" "Update animation (keyed transforms)"  )
}

FBX_EXPORT_PROPS = {
    'AdvOptGrp|Collada|FrameRate': 24.0,
    'AdvOptGrp|Collada|SingleMatrix': True,
    'AdvOptGrp|Collada|Triangulate': True,
    'AdvOptGrp|Dxf|Deformation': True,
    'AdvOptGrp|Dxf|Triangulate': True,
    'AdvOptGrp|Fbx|AsciiFbx': 'Binary',#(POSSIBLE VALUES: "Binary" "ASCII"  )
    'AdvOptGrp|Fbx|ExportFileVersion': 'FBX202000',#(POSSIBLE VALUES: "FBX202000" "FBX201900" "FBX201800" "FBX201600" "FBX201400" "FBX201300" "FBX201200" "FBX201100" "FBX201000" "FBX200900" "FBX200611"  )
    'AdvOptGrp|FileFormat|Acclaim_AMC|MotionFrameRange': True,
    'AdvOptGrp|FileFormat|Acclaim_AMC|MotionFrameRateUsed': True,
    'AdvOptGrp|FileFormat|Acclaim_AMC|MotionTranslation': True,
    'AdvOptGrp|FileFormat|Acclaim_AMC|MotionWriteDefaultAsBaseTR': False,
    'AdvOptGrp|FileFormat|Acclaim_ASF|MotionFrameRange': True,
    'AdvOptGrp|FileFormat|Acclaim_ASF|MotionFrameRateUsed': True,
    'AdvOptGrp|FileFormat|Acclaim_ASF|MotionTranslation': True,
    'AdvOptGrp|FileFormat|Acclaim_ASF|MotionWriteDefaultAsBaseTR': False,
    'AdvOptGrp|FileFormat|Biovision_BVH|MotionTranslation': True,
    'AdvOptGrp|FileFormat|Motion_Base|MotionC3DRealFormat': False,
    'AdvOptGrp|FileFormat|Motion_Base|MotionFrameRate': 30.0,
    'AdvOptGrp|FileFormat|Motion_Base|MotionFromGlobalPosition': True,
    'AdvOptGrp|FileFormat|Motion_Base|MotionGapsAsValidData': False,
    'AdvOptGrp|FileFormat|Obj|Deformation': True,
    'AdvOptGrp|FileFormat|Obj|Triangulate': True,
    'IncludeGrp|Animation|BakeComplexAnimation': False,
    'IncludeGrp|Animation|BakeComplexAnimation|BakeFrameEnd': 48,
    'IncludeGrp|Animation|BakeComplexAnimation|BakeFrameStart': 1,
    'IncludeGrp|Animation|BakeComplexAnimation|BakeFrameStep': 1,
    'IncludeGrp|Animation|BakeComplexAnimation|HideComplexAnimationBakedWarning': False,
    'IncludeGrp|Animation|BakeComplexAnimation|ResampleAnimationCurves': False,
    'IncludeGrp|Animation|ConstraintsGrp|Character': False,
    'IncludeGrp|Animation|ConstraintsGrp|Constraint': False,
    'IncludeGrp|Animation|CurveFilter|CurveFilterApplyCstKeyRed': False,
    'IncludeGrp|Animation|CurveFilter|CurveFilterApplyCstKeyRed|AutoTangentsOnly': True,
    'IncludeGrp|Animation|CurveFilter|CurveFilterApplyCstKeyRed|CurveFilterCstKeyRedOPrec': 0.009,
    'IncludeGrp|Animation|CurveFilter|CurveFilterApplyCstKeyRed|CurveFilterCstKeyRedRPrec': 0.009,
    'IncludeGrp|Animation|CurveFilter|CurveFilterApplyCstKeyRed|CurveFilterCstKeyRedSPrec': 0.004,
    'IncludeGrp|Animation|CurveFilter|CurveFilterApplyCstKeyRed|CurveFilterCstKeyRedTPrec': 0.0001,
    'IncludeGrp|Animation|Deformation|ShapeAttributes': False,
    'IncludeGrp|Animation|Deformation|ShapeAttributes|ShapeAttributesValues': 'Relative',#(POSSIBLE VALUES: "Relative" "Absolute"  )
    'IncludeGrp|Animation|ExtraGrp|RemoveSingleKey': False,
    'IncludeGrp|Animation|ExtraGrp|UseSceneName': False,
    'IncludeGrp|Animation|PointCache': False,
    'IncludeGrp|Animation|PointCache|SelectionSetNameAsPointCache': ' ',#(POSSIBLE VALUES: " " "defaultLightSet" "defaultObjectSet"  )
    'IncludeGrp|BindPose': True,
    'IncludeGrp|BypassRrsInheritance': False,
    'IncludeGrp|EmbedTextureGrp|EmbedTexture': False,
    'IncludeGrp|Geometry|AnimationOnly': False,
    'IncludeGrp|Geometry|ContainerObjects': True,
    'IncludeGrp|Geometry|GeometryNurbsSurfaceAs': 'NURBS',#(POSSIBLE VALUES: "NURBS" "Interactive Display Mesh" "Software Render Mesh"  )
    'IncludeGrp|Geometry|Instances': False,
    'IncludeGrp|Geometry|SelectionSet': False,
    'IncludeGrp|Geometry|SmoothMesh': True,
    'IncludeGrp|Geometry|SmoothingGroups': False,
    'IncludeGrp|Geometry|TangentsandBinormals': False,
    'IncludeGrp|Geometry|Triangulate': False,
    'IncludeGrp|Geometry|expHardEdges': False,
    'IncludeGrp|InputConnectionsGrp|IncludeChildren': True,
    'IncludeGrp|InputConnectionsGrp|InputConnections': True,
    'IncludeGrp|PivotToNulls': False,
}

def getFbxDefaults(isExport=False):
    common = FBX_COMMON_PROPS.copy()
    common.update(FBX_EXPORT_PROPS if isExport else FBX_IMPORT_PROPS)

    return common

def findFbxKey(searchKey, isExport=False):
    preset = getFbxDefaults(isExport=isExport)
    keys = []

    for key, value in preset.items():
        if key.endswith(searchKey):
            keys.append(key)

    if len(keys) == 1:
        return keys[0]

    if len(keys) == 0:
        print("Key '{0}' not found for".format(searchKey), "export" if isExport else "import")
    else:
        print("Key '{0}' is ambiguous :".format(searchKey), " or ".join(keys))
    return None

def setFBXProps(isExport=False, resetFirst=True, **kwargs):
    if resetFirst:
        mc.FBXResetExport() if isExport else mc.FBXResetImport()

    preset = getFbxDefaults(isExport=isExport)
    
    for key, value in kwargs.items():
        foundKey = findFbxKey(key, isExport=isExport)
        if foundKey is None:
            continue
            
        if isinstance(value, bool):
            value = 'true' if value else 'false'
        elif isinstance(value, str):
            value = "\"" + value + "\""
        
        cmd = "FBXProperty \"{0}|{1}\" -v {2}".format("Export" if isExport else "Import", foundKey, value)
        mel.eval(cmd)

UNREAL_EXPORT = {
    "IncludeChildren":False,
    "InputConnections":False,
    "UseSceneName":True,
    "SmoothingGroups":True,
    "SmoothMesh":False,
    "SelectionSet":True,
    "ExportFileVersion":"FBX201800",#what about "FBX202000" ?
}

def importFBX(path, reference=False, namespace=None, returnNewNodes=False, **kwargs):
    setFBXProps(False, True, **kwargs)

    if reference:
        return mc.file(path ,reference=True, type="Fbx", ignoreVersion=True, mergeNamespacesOnClash=True, namespace=namespace, returnNewNodes=False)

    mel.eval("FBXImport -f \""+ path.replace("\\", "/") +"\"")

def exportFBX(path, exportSel=False, exportObjs=None, **kwargs):
    setFBXProps(True, True, **kwargs)

    if exportSel and not exportObjs is None:
        mc.select(exportObjs, noExpand=True)
    
    cmd = "FBXExport -f \""+ path.replace("\\", "/") +"\""

    if exportSel:
        cmd += " -s"

    mel.eval(cmd)