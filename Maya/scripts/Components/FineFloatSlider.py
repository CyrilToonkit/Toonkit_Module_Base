import maya.cmds as mc

CHANNELS = ["tx", "ty", "tz", "rx", "ry", "rz", "sx", "sy", "sz"]

class FineFloatSlider():
    def __init__(self, inName="FineFloatSlider", inAttributes=None, inSetValueCall=None, inValue=None, inMin=-100.0, inMax=100.0, inPre=4, inStep=0.0001, inParent=None):
        self.name = inName
        self.attributes = None
        self.setValueCall = None
        
        self._valueCtrl = None
        self._minCtrl = None
        self._maxCtrl = None
        self._minBt = None
        self._maxBt = None

        self.buildUI(inValue=inValue, inMin=inMin, inMax=inMax, inPre=inPre, inStep=inStep, inParent=inParent)

        self.setSource(inAttributes=inAttributes, inSetValueCall=inSetValueCall, inValue=None)
        
    def buildUI(self, inValue=0, inMin=-100.0, inMax=100.0, inPre=4, inStep=0.0001, inParent=None):
        shortName = self.name.split("|")[-1]
        nameLength = len(shortName) * 6

        rowLayoutArgs = {
            "numberOfColumns":5,
            "columnWidth5":(80, 45, 270 + nameLength, 45, 80),
            "adjustableColumn":3,
        }
        if not inParent is None:
            rowLayoutArgs["parent"] = inParent

        self.name = mc.rowLayout(self.name, **rowLayoutArgs)

        self._minCtrl = mc.floatFieldGrp(shortName + "_min", label='Min', numberOfFields=1, columnWidth=[(1, 20), (2, 50)], value1=inMin, pre=inPre, step=inStep, changeCommand=self._minChanged)
        self._minBt = mc.button(shortName + "_minBT", label='Set min',command=self.setMin)

        self._valueCtrl = mc.floatSliderGrp(
            shortName + "_value", label=shortName, field=True, pre=inPre, step=inStep, minValue=inMin, maxValue=inMax, fieldMinValue=inMin, fieldMaxValue=inMax,
            value=inValue or 0.0, columnWidth=[(1, nameLength), (2, 50)], dragCommand=self._valueChanged, changeCommand=self._valueChanged
            )

        self._maxBt = mc.button(shortName + "_maxBT", label='Set max',command=self.setMax)
        self._maxCtrl = mc.floatFieldGrp(shortName + "_max", label='Max', numberOfFields=1, columnWidth=[(1, 20), (2, 50)], value1=inMax, pre=inPre, step=inStep, changeCommand=self._maxChanged)

        mc.setParent(upLevel=True)

    def setValue(self, inValue):
        if mc.floatFieldGrp(self._minCtrl, query=True, value1=True) > inValue:
            mc.floatFieldGrp(self._minCtrl, edit=True, value1=inValue)
            self.minChanged()
        elif mc.floatFieldGrp(self._maxCtrl, query=True, value1=True) < inValue:
            mc.floatFieldGrp(self._maxCtrl, edit=True, value1=inValue)
            self.maxChanged()
            
        mc.floatSliderGrp(self._valueCtrl, edit=True, value=inValue)

    def setSource(self, inAttributes=None, inSetValueCall=None, inValue=None):
        value = inValue

        if not inAttributes is None:
            self.attributes = inAttributes

            if value is None:
                for attr in self.attributes.split(","):
                    try:
                        value = mc.getAttr(attr)
                        break
                    except Exception as e:
                        mc.warning(e)

        if not inSetValueCall is None:
            self.setValueCall = inSetValueCall

        if not value is None:
            self.setValue(value)

    def _minChanged(self, *args):
        value = mc.floatFieldGrp(self._minCtrl, query=True, value1=True)
        mc.floatSliderGrp(self._valueCtrl, edit=True, minValue=value, fieldMinValue=value)

    def setMin(self, *args):
        value = mc.floatSliderGrp(self._valueCtrl, query=True, value=True)
        mc.floatFieldGrp(self._minCtrl, edit=True, value1=value)
        self._minChanged()

    def _maxChanged(self, *args):
        value = mc.floatFieldGrp(self._maxCtrl, query=True, value1=True)
        mc.floatSliderGrp(self._valueCtrl, edit=True, maxValue=value, fieldMaxValue=value)

    def setMax(self, *args):
        value = mc.floatSliderGrp(self._valueCtrl, query=True, value=True)
        mc.floatFieldGrp(self._maxCtrl, edit=True, value1=value)
        self._maxChanged()
        
    def _valueChanged(self, *args):
        value = mc.floatSliderGrp(self._valueCtrl, query=True, value=True)

        if not self.attributes is None and len(self.attributes) > 0:
            for attr in self.attributes.split(","):
                try:
                    mc.setAttr(attr, value)
                except Exception as e:
                    mc.warning(e)
        
        if not self.setValueCall is None:
            try:
                self.setValueCall(value)
            except Exception as e:
                mc.warning(e)

    @staticmethod
    def TransformUI(inObject, inChannels=None):
        assert mc.objExists(inObject) and mc.nodeType(inObject) == "transform", "Object {} does not exist or is not a tranform !"

        inChannels = inChannels or CHANNELS
        
        sliders = []

        window = mc.window(title='Fine tuner')
        mc.columnLayout(adj=True)
        
        for channel in inChannels:
            sliders.append(
                FineFloatSlider(
                    inName=channel, inAttributes=inObject + "." + channel, inSetValueCall=None,
                    inValue=None, inMin=-100.0, inMax=100.0, inPre=4, inStep=0.0001, inParent=None
                )
            )

        mc.showWindow( window )

        return sliders

    @staticmethod
    def ChannelBoxUI():
        channels = mc.channelBox("mainChannelBox", query=True, selectedMainAttributes=True)
        
        assert not channels is None,"Please select some attributes in the channelBox !"

        selectedObjs = mc.ls(sl=True)

        sliders = []

        window = mc.window(title='Fine tuner')
        mc.columnLayout(adj=True)
        
        for channel in channels:
            channelsStr = ",".join([obj + "." + channel for obj in selectedObjs])

            sliders.append(
                FineFloatSlider(
                    inName=channel, inAttributes=channelsStr, inSetValueCall=None,
                    inValue=None, inMin=-100.0, inMax=100.0, inPre=4, inStep=0.0001, inParent=None
                )
            )

        mc.showWindow( window )

        return sliders