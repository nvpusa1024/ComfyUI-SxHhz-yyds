# -*- coding: utf-8 -*-
import sys, os, io
root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, root)
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
import nodes
print("POSE:", len(nodes.POSE_CHOICES), "| OUTFIT:", len(nodes.OUTFIT_CHOICES))
loader = nodes.PoseOutfitPresetLoader()
r = loader.load(pose=nodes.POSE_CHOICES[0], outfit=nodes.OUTFIT_CHOICES[0], top_opacity="5 nude", bottom_opacity="0 opaque", full_opacity="0 opaque", use_chinese=False)
print("[top=5] EN =>", r[0])
r2 = loader.load(pose=nodes.POSE_CHOICES[0], outfit=nodes.OUTFIT_CHOICES[0], top_opacity="3 clear", bottom_opacity="2 half", full_opacity="4 extreme", use_chinese=False)
print("[3,2,4] EN =>", r2[0])
r3 = loader.load(pose="none", outfit=nodes.OUTFIT_CHOICES[0], top_opacity="0 opaque", bottom_opacity="0 opaque", full_opacity="0 opaque", use_chinese=True)
print("[outfit-only zh] =>", r3[0])
a = nodes.PromptAssembler().assemble(pose_prompt=r[0], outfit_prompt=r2[0], scene="dim candlelit bedroom", lighting="dramatic side lighting", camera="cinematic 85mm shallow depth of field", quality="8K masterpiece photorealistic", negative="cartoon watermark extra fingers")
print("[full positive] =>", a[0])
print("[negative] =>", a[1])
print("DONE")
