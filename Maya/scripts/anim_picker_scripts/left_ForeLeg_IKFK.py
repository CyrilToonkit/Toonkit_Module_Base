import pymel.core as pc
import tkRig

def do(inNs):
    IK_To_FK = [
        {"Left_ForeLeg_FK1":
            {"matchR":"Left_ForeLeg_Bone_0",
             "sx":"(TK_Left_ForeLeg_Root_SetupParameters.Left_ForeLeg_Bone0_length/TK_Left_ForeLeg_Root_SetupParameters.Left_ForeLeg_Bone0_Init)*TK_Left_ForeLeg_Root_SetupParameters.Left_ForeLeg_Scale",
             "t":[0,0,0]}
        },
        
        {"Left_ForeLeg_FK2":
            {"matchR":"Left_ForeLeg_Bone_1",
             "sx":"(TK_Left_ForeLeg_Root_SetupParameters.Left_ForeLeg_Bone1_length/TK_Left_ForeLeg_Root_SetupParameters.Left_ForeLeg_Bone1_Init)*TK_Left_ForeLeg_Root_SetupParameters.Left_ForeLeg_Scale",
             "t":[0,0,0]}
        },
        
        {"Left_ForeLeg_Foot_FK_1":
            {"match":"Left_ForeLeg_FK_Eff_IKREF"}
        },
        
        {"Left_ForeLeg_Foot_FK_2":
            {"match":"Left_IK_Tip"}
        },
        
        {"Left_ForeLeg_Middle":
            {"match":"Left_ForeLeg_Middle"}
        }
    ]

    FK_To_IK = [
        {"Left_ForeLeg_FK1":
            {"check":("abs(Left_ForeLeg_FK1.translateX) <= 0.002", "Left_ForeLeg_FK1 translateX is not 0"),
             "check":("abs(Left_ForeLeg_FK1.translateY) <= 0.002", "Left_ForeLeg_FK1 translateY is not 0"),
             "check":("abs(Left_ForeLeg_FK1.translateZ) <= 0.002", "Left_ForeLeg_FK1 translateZ is not 0"),}
        },
        
        {"Left_ForeLeg_IK":
            {"match":"Left_ForeLeg_IK_FKREF",
            "Bone0_Scale":"Left_ForeLeg_FK1.sx",
            "Bone1_Scale":"Left_ForeLeg_FK2.sx",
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
        {"Left_ForeLeg_Tip":
            {"match":"Left_Foot_Tip_FKREF"}
        },
        {"Left_ForeLeg_Reverse":
            {"match":"Left_Foot_Reverse_0_FKREF"}
        },
        
        {"Left_IK_Tip":
            {"match":"Left_ForeLeg_Foot_FK_2"}
        },
        
        {"Left_ForeLeg_upV":
            {"matchPV":("Left_ForeLeg_FK1", "Left_ForeLeg_FK2", "TK_Left_ForeLeg_FK_Bone_1_Eff")}
        },
        
        {"Left_ForeLeg_Middle":
           {"match":"Left_ForeLeg_Middle"}
        }
    ]

    tkRig.toggleInPlace("Left_ForeLeg_ParamHolder.IKFK", 0.0, IK_To_FK, 1.0, FK_To_IK, inNs)