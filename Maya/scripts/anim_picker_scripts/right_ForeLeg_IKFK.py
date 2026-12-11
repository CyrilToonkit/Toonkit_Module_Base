import pymel.core as pc
import tkRig

def do(inNs):
    IK_To_FK = [
        {"Right_ForeLeg_FK1":
            {"matchR":"Right_ForeLeg_Bone_0",
             "sx":"(TK_Right_ForeLeg_Root_SetupParameters.Right_ForeLeg_Bone0_length/TK_Right_ForeLeg_Root_SetupParameters.Right_ForeLeg_Bone0_Init)*TK_Right_ForeLeg_Root_SetupParameters.Right_ForeLeg_Scale",
             "t":[0,0,0]}
        },
        
        {"Right_ForeLeg_FK2":
            {"matchR":"Right_ForeLeg_Bone_1",
             "sx":"(TK_Right_ForeLeg_Root_SetupParameters.Right_ForeLeg_Bone1_length/TK_Right_ForeLeg_Root_SetupParameters.Right_ForeLeg_Bone1_Init)*TK_Right_ForeLeg_Root_SetupParameters.Right_ForeLeg_Scale",
             "t":[0,0,0]}
        },
        
        {"Right_ForeLeg_Foot_FK_1":
            {"match":"Right_ForeLeg_FK_Eff_IKREF"}
        },
        
        {"Right_ForeLeg_Foot_FK_2":
            {"match":"Right_IK_Tip"}
        },
        
        {"Right_ForeLeg_Middle":
            {"match":"Right_ForeLeg_Middle"}
        }
    ]

    FK_To_IK = [
        {"Right_ForeLeg_FK1":
            {"check":("abs(Right_ForeLeg_FK1.translateX) <= 0.002", "Right_ForeLeg_FK1 translateX is not 0"),
             "check":("abs(Right_ForeLeg_FK1.translateY) <= 0.002", "Right_ForeLeg_FK1 translateY is not 0"),
             "check":("abs(Right_ForeLeg_FK1.translateZ) <= 0.002", "Right_ForeLeg_FK1 translateZ is not 0"),}
        },
        
        {"Right_ForeLeg_IK":
            {"match":"Right_ForeLeg_IK_FKREF",
            "Bone0_Scale":"Right_ForeLeg_FK1.sx",
            "Bone1_Scale":"Right_ForeLeg_FK2.sx",
            "Roll":0,
            "StickJoint":0,
            "Stretch":1,
            "Squash":0,
            "Bank":0,
            "SoftDistance":0,
            "FootRoll":0,
            "ToeRaise":0
            }
        },
        {"Right_ForeLeg_Tip":
            {"match":"Right_Foot_Tip_FKREF"}
        },
        {"Right_ForeLeg_Reverse":
            {"match":"Right_Foot_Reverse_0_FKREF"}
        },
        
        {"Right_IK_Tip":
            {"match":"Right_ForeLeg_Foot_FK_2"}
        },
        
        {"Right_ForeLeg_upV":
            {"matchPV":("Right_ForeLeg_FK1", "Right_ForeLeg_FK2", "TK_Right_ForeLeg_FK_Bone_1_Eff")}
        },
        
        {"Right_ForeLeg_Middle":
           {"match":"Right_ForeLeg_Middle"}
        }
    ]

    tkRig.toggleInPlace("Right_ForeLeg_ParamHolder.IKFK", 0.0, IK_To_FK, 1.0, FK_To_IK, inNs)