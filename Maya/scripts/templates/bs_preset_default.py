[
    #Brows
    {"source":"brow_Dn",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_wide), "outputs":[
        {"function":("cutBsFromInfluences", "$sourceNode", "$targetNode", ("L_browA", "L_browB", "L_browC", "L_browD", "L_browE"), "L_browCut"), "outputs":[{},{},{},{},{}]},
        {"function":("cutBsFromInfluences", "$sourceNode", "$targetNode", ("R_browA", "R_browB", "R_browC", "R_browD", "R_browE"), "R_browCut"), "outputs":[{},{},{},{},{}]},
    ]},
    {"source":"brow_Up",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_wide), "outputs":[
        {"function":("cutBsFromInfluences", "$sourceNode", "$targetNode", ("L_browA", "L_browB", "L_browC", "L_browD", "L_browE"), "L_browCut"), "outputs":[{},{},{},{},{}]},
        {"function":("cutBsFromInfluences", "$sourceNode", "$targetNode", ("R_browA", "R_browB", "R_browC", "R_browD", "R_browE"), "R_browCut"), "outputs":[{},{},{},{},{}]},
    ]},
    {"source":"brow_In",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_short), "outputs":[{},{}]},
    {"source":"brow_Out",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_short), "outputs":[{},{}]},

    #Eyes
    {"source":"lowerEyelid_Dn",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_short), "outputs":[
        {"function":("cutBsFromInfluences", "$sourceNode", "$targetNode", ("L_eyeLidA", "L_eyeLidB", "L_eyeLidC"), "eyeLidCut"), "outputs":[{},{},{}]},
        {"function":("cutBsFromInfluences", "$sourceNode", "$targetNode", ("R_eyeLidA", "R_eyeLidB", "R_eyeLidC"), "eyeLidCut"), "outputs":[{},{},{}]},
    ]},
    {"source":"lowerEyelid_Up",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_short), "outputs":[
        {"function":("cutBsFromInfluences", "$sourceNode", "$targetNode", ("L_eyeLidA", "L_eyeLidB", "L_eyeLidC"), "eyeLidCut"), "outputs":[{},{},{}]},
        {"function":("cutBsFromInfluences", "$sourceNode", "$targetNode", ("R_eyeLidA", "R_eyeLidB", "R_eyeLidC"), "eyeLidCut"), "outputs":[{},{},{}]},
    ]},

    {"source":"upperEyelid_Dn",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_short), "outputs":[
        {"function":("cutBsFromInfluences", "$sourceNode", "$targetNode", ("L_eyeLidA", "L_eyeLidB", "L_eyeLidC"), "eyeLidCut"), "outputs":[{},{},{}]},
        {"function":("cutBsFromInfluences", "$sourceNode", "$targetNode", ("R_eyeLidA", "R_eyeLidB", "R_eyeLidC"), "eyeLidCut"), "outputs":[{},{},{}]},
    ]},
    {"source":"upperEyelid_Up",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_short), "outputs":[
        {"function":("cutBsFromInfluences", "$sourceNode", "$targetNode", ("L_eyeLidA", "L_eyeLidB", "L_eyeLidC"), "eyeLidCut"), "outputs":[{},{},{}]},
        {"function":("cutBsFromInfluences", "$sourceNode", "$targetNode", ("R_eyeLidA", "R_eyeLidB", "R_eyeLidC"), "eyeLidCut"), "outputs":[{},{},{}]},
    ]},

    #Cheeks
    {"source":"cheekBone_Dn",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_short), "outputs":[
        {"function":("cutBsFromInfluences", "$sourceNode", "$targetNode", ("L_cheekBoneA", "L_cheekBoneB", "L_cheekBoneC"), "cheekBoneCut"), "outputs":[{},{},{}]},
        {"function":("cutBsFromInfluences", "$sourceNode", "$targetNode", ("R_cheekBoneA", "R_cheekBoneB", "R_cheekBoneC"), "cheekBoneCut"), "outputs":[{},{},{}]},
    ]},
    {"source":"cheekBone_Up",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_short), "outputs":[
        {"function":("cutBsFromInfluences", "$sourceNode", "$targetNode", ("L_cheekBoneA", "L_cheekBoneB", "L_cheekBoneC"), "cheekBoneCut"), "outputs":[{},{},{}]},
        {"function":("cutBsFromInfluences", "$sourceNode", "$targetNode", ("R_cheekBoneA", "R_cheekBoneB", "R_cheekBoneC"), "cheekBoneCut"), "outputs":[{},{},{}]},
    ]},
    {"source":"cheekBone_In",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_short), "outputs":[{},{}]},
    {"source":"cheekBone_Out",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_short), "outputs":[{},{}]},

    {"source":"cheek_Bw",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_short), "outputs":[{},{}]},
    {"source":"cheek_Dn",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_short), "outputs":[{},{}]},
    {"source":"cheek_Fw",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_short), "outputs":[{},{}]},
    {"source":"cheek_In",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_short), "outputs":[{},{}]},
    {"source":"cheek_Out",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_short), "outputs":[{},{}]},
    {"source":"cheek_Up",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_short), "outputs":[{},{}]},

    #Nose
    {"source":"noseDilate_In",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_short), "outputs":[{},{}]},
    {"source":"noseDilate_Out",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_short), "outputs":[{},{}]},
    {"source":"nose_Dn",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_mid), "outputs":[{},{}]},
    {"source":"nose_Up",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_mid), "outputs":[{},{}]},
    {"source":"nose_In",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_short), "outputs":[{},{}]},
    {"source":"nose_Out",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_short), "outputs":[{},{}]},

    {"source":"snear_Dn",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_mid), "outputs":[{},{}]},
    {"source":"snear_Up",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_mid), "outputs":[{},{}]},

    #Chin/Jaw
    {"source":"chin_Dn" },
    {"source":"chin_Up" },
    
    {"source":"jawMuscle",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_short), "outputs":[{},{}]},

    #Neck
    {"source":"neck",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_wide), "outputs":[{},{}]},
    {"source":"neckSide",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_wide), "outputs":[{},{}]},

    #Lower lips
    {"source":"lowerLip_Dn", "function":("cutBsFromInfluences", "$sourceNode", "$targetNode", ("L_lip", "Center_lip", "R_lip"), "lipsCut"), "outputs":[{},{},{}]},
    {"source":"lowerLip_Up", "function":("cutBsFromInfluences", "$sourceNode", "$targetNode", ("L_lip", "Center_lip", "R_lip"), "lipsCut"), "outputs":[{},{},{}]},

    {"source":"lowerLipCurl_Bw",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_mid), "outputs":[{},{}]},
    {"source":"lowerLipCurl_Fw",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_mid), "outputs":[{},{}]},
    {"source":"lowerLipPuff_Bw",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_mid), "outputs":[{},{}]},
    {"source":"lowerLipPuff_Fw",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_mid), "outputs":[{},{}]},

    {"source":"lowerLip_Bw",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_mid), "outputs":[{},{}]},
    {"source":"lowerLip_Fw",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_mid), "outputs":[{},{}]},

    #Upper lips
    {"source":"upperLip_Dn", "function":("cutBsFromInfluences", "$sourceNode", "$targetNode", ("L_lip", "Center_lip", "R_lip"), "lipsCut"), "outputs":[{},{},{}]},
    {"source":"upperLip_Up", "function":("cutBsFromInfluences", "$sourceNode", "$targetNode", ("L_lip", "Center_lip", "R_lip"), "lipsCut"), "outputs":[{},{},{}]},

    {"source":"upperLipCurl_Bw",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_mid), "outputs":[{},{}]},
    {"source":"upperLipCurl_Fw",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_mid), "outputs":[{},{}]},
    {"source":"upperLipPuff_Bw",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_mid), "outputs":[{},{}]},
    {"source":"upperLipPuff_Fw",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_mid), "outputs":[{},{}]},

    {"source":"upperLip_Bw",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_mid), "outputs":[{},{}]},
    {"source":"upperLip_Fw",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_mid), "outputs":[{},{}]},

    #Mouth
    {"source":"mouthCorner_Dn",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_mid), "outputs":[{},{}]},
    {"source":"mouthCorner_Up",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_mid), "outputs":[{},{}]},
    {"source":"mouthRot_Ng" },
    {"source":"mouthRot_Ps" },
    {"source":"mouthSide_Lft" },
    {"source":"mouthSide_Rgt" },
    {"source":"mouth_Dn" },
    {"source":"mouth_In",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_short), "outputs":[{},{}]},
    {"source":"mouth_Out",      "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_short), "outputs":[{},{}]},
    {"source":"mouth_Up" },

    {"source":"pinch",          "function":("cutLeftRight", "$targetNode", "$sourceNode", self.treshold_mid), "outputs":[
        {"function":("cutBsFromInfluences", "$sourceNode", "$targetNode", ("L_pinchA", "L_pinchB", "L_pinchC", "L_pinchD", "L_pinchE", "L_pinchF", "L_pinchG", "L_pinchH"), "L_pinchCut"), "outputs":[{},{},{},{},{},{},{},{}]},
        {"function":("cutBsFromInfluences", "$sourceNode", "$targetNode", ("R_pinchA", "R_pinchB", "R_pinchC", "R_pinchD", "R_pinchE", "R_pinchF", "R_pinchG", "R_pinchH"), "R_pinchCut"), "outputs":[{},{},{},{},{},{},{},{}]},
    ]},

    {"source":"mouth_Open" },
    {"source":"mouth_OpenCorr" },
]