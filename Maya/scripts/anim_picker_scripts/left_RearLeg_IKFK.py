import pymel.core as pc
import tkRig

def do(inNs):
    IK_To_FK = [
        {"Left_RearLeg_FK1":
            {"matchR":"Left_RearLeg_Bone_0",
             "sx":"(TK_Left_RearLeg_Root_SetupParameters.Left_RearLeg_Bone0_length/TK_Left_RearLeg_Root_SetupParameters.Left_RearLeg_Bone0_Init)*TK_Left_RearLeg_Root_SetupParameters.Left_RearLeg_Scale",
             "t":[0,0,0]}
        },
        
        {"Left_RearLeg_FK2":
            {"matchR":"Left_RearLeg_Bone_1",
             "sx":"(TK_Left_RearLeg_Root_SetupParameters.Left_RearLeg_Bone1_length/TK_Left_RearLeg_Root_SetupParameters.Left_RearLeg_Bone1_Init)*TK_Left_RearLeg_Root_SetupParameters.Left_RearLeg_Scale",
             "t":[0,0,0]}
        },
        
        {"Left_RearLeg_Foot_FK_1":
            {"match":"Left_RearLeg_FK_Eff_IKREF"}
        },
        
        {"Left_RearLeg_Foot_FK_2":
            {"match":"Left_IK_Tip"}
        },
        
        {"Left_RearLeg_Middle":
            {"match":"Left_RearLeg_Middle"}
        }
    ]

    FK_To_IK = [
        {"Left_RearLeg_FK1":
            {"check":("abs(Left_RearLeg_FK1.translateX) <= 0.002", "Left_RearLeg_FK1 translateX is not 0"),
             "check":("abs(Left_RearLeg_FK1.translateY) <= 0.002", "Left_RearLeg_FK1 translateY is not 0"),
             "check":("abs(Left_RearLeg_FK1.translateZ) <= 0.002", "Left_RearLeg_FK1 translateZ is not 0"),}
        },
        
        {"Left_RearLeg_IK":
            {"match":"Left_RearLeg_IK_FKREF",
            "Bone0_Scale":"Left_RearLeg_FK1.sx",
            "Bone1_Scale":"Left_RearLeg_FK2.sx",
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
        {"Left_RearLeg_Tip":
            {"match":"Left_Foot_Tip_FKREF"}
        },
        {"Left_RearLeg_Reverse":
            {"match":"Left_Foot_Reverse_0_FKREF"}
        },
        
        {"Left_IK_Tip":
            {"match":"Left_RearLeg_Foot_FK_2"}
        },
        
        {"Left_RearLeg_upV":
            {"matchPV":("Left_RearLeg_FK1", "Left_RearLeg_FK2", "TK_Left_RearLeg_FK_Bone_1_Eff")}
        },
        
        {"Left_RearLeg_Middle":
           {"match":"Left_RearLeg_Middle"}
        }
    ]

    tkRig.toggleInPlace("Left_RearLeg_ParamHolder.IKFK", 0.0, IK_To_FK, 1.0, FK_To_IK, inNs)