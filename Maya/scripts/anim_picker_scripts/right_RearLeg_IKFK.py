import pymel.core as pc
import tkRig

def do(inNs):
    IK_To_FK = [
        {"Right_RearLeg_FK1":
            {"matchR":"Right_RearLeg_Bone_0",
             "sx":"(TK_Right_RearLeg_Root_SetupParameters.Right_RearLeg_Bone0_length/TK_Right_RearLeg_Root_SetupParameters.Right_RearLeg_Bone0_Init)*TK_Right_RearLeg_Root_SetupParameters.Right_RearLeg_Scale",
             "t":[0,0,0]}
        },
        
        {"Right_RearLeg_FK2":
            {"matchR":"Right_RearLeg_Bone_1",
             "sx":"(TK_Right_RearLeg_Root_SetupParameters.Right_RearLeg_Bone1_length/TK_Right_RearLeg_Root_SetupParameters.Right_RearLeg_Bone1_Init)*TK_Right_RearLeg_Root_SetupParameters.Right_RearLeg_Scale",
             "t":[0,0,0]}
        },
        
        {"Right_RearLeg_Foot_FK_1":
            {"match":"Right_RearLeg_FK_Eff_IKREF"}
        },
        
        {"Right_RearLeg_Foot_FK_2":
            {"match":"Right_IK_Tip"}
        },
        
        {"Right_RearLeg_Middle":
            {"match":"Right_RearLeg_Middle"}
        }
    ]

    FK_To_IK = [
        {"Right_RearLeg_FK1":
            {"check":("abs(Right_RearLeg_FK1.translateX) <= 0.002", "Right_RearLeg_FK1 translateX is not 0"),
             "check":("abs(Right_RearLeg_FK1.translateY) <= 0.002", "Right_RearLeg_FK1 translateY is not 0"),
             "check":("abs(Right_RearLeg_FK1.translateZ) <= 0.002", "Right_RearLeg_FK1 translateZ is not 0"),}
        },
        
        {"Right_RearLeg_IK":
            {"match":"Right_RearLeg_IK_FKREF",
            "Bone0_Scale":"Right_RearLeg_FK1.sx",
            "Bone1_Scale":"Right_RearLeg_FK2.sx",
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
        {"Right_RearLeg_Tip":
            {"match":"Right_Foot_Tip_FKREF"}
        },
        {"Right_RearLeg_Reverse":
            {"match":"Right_Foot_Reverse_0_FKREF"}
        },
        
        {"Right_IK_Tip":
            {"match":"Right_RearLeg_Foot_FK_2"}
        },
        
        {"Right_RearLeg_upV":
            {"matchPV":("Right_RearLeg_FK1", "Right_RearLeg_FK2", "TK_Right_RearLeg_FK_Bone_1_Eff")}
        },
        
        {"Right_RearLeg_Middle":
           {"match":"Right_RearLeg_Middle"}
        }
    ]

    tkRig.toggleInPlace("Right_RearLeg_ParamHolder.IKFK", 0.0, IK_To_FK, 1.0, FK_To_IK, inNs)