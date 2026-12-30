# -*- coding: utf-8 -*-
import sys, os, io
root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, root)
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
import nodes
print("registered:", list(nodes.NODE_CLASS_MAPPINGS.keys()))
print("display:", nodes.NODE_DISPLAY_NAME_MAPPINGS)
print("POSE choices:", len(nodes.POSE_CHOICES), "| OUTFIT choices:", len(nodes.OUTFIT_CHOICES), "| SCENE choices:", len(nodes.SCENE_CHOICES), "| ANGLE choices:", len(nodes.ANGLE_CHOICES))
assert len(nodes.POSE_CHOICES) == 217
assert len(nodes.OUTFIT_CHOICES) == 220
assert len(nodes.SCENE_CHOICES) == 60
assert len(nodes.ANGLE_CHOICES) == 53
assert "SxHhz_kuaibo" in nodes.NODE_CLASS_MAPPINGS
assert nodes.NODE_DISPLAY_NAME_MAPPINGS["SxHhz_kuaibo"] == "kuaibo"
bad_pose = [c for c in nodes.POSE_CHOICES if nodes._parse_choice(c, nodes.POSESDIR) is None]
bad_outfit = [c for c in nodes.OUTFIT_CHOICES if nodes._parse_choice(c, nodes.OUTFITSDIR) is None]
bad_scene = [c for c in nodes.SCENE_CHOICES if nodes._parse_choice(c, nodes.SCENESDIR) is None]
bad_angle = [c for c in nodes.ANGLE_CHOICES if nodes._parse_choice(c, nodes.ANGLESDIR) is None]
print("unparsable pose:", len(bad_pose), "| unparsable outfit:", len(bad_outfit), "| unparsable scene:", len(bad_scene), "| unparsable angle:", len(bad_angle))
assert not bad_pose and not bad_outfit and not bad_scene and not bad_angle
loader = nodes.PoseOutfitPresetLoader()
r = loader.load(pose=nodes.POSE_CHOICES[0], outfit=nodes.OUTFIT_CHOICES[0], scene=nodes.SCENE_CHOICES[0], angle=nodes.ANGLE_CHOICES[0], top_opacity="5 nude", bottom_opacity="0 opaque", full_opacity="0 opaque", use_chinese=False)
print("pose+outfit+scene+angle+top-nude =>", r[0][:220])
assert r[0] != "(none)"
r2 = loader.load(pose=nodes.POSE_CHOICES[0], outfit="none", scene="none", angle="none", top_opacity="0 opaque", bottom_opacity="0 opaque", full_opacity="0 opaque", use_chinese=False)
print("pose-only =>", r2[0][:100])
assert r2[0] != "(none)"
r3 = loader.load(pose="none", outfit=nodes.OUTFIT_CHOICES[0], scene="none", angle="none", top_opacity="3 clear", bottom_opacity="2 half", full_opacity="4 extreme", use_chinese=True)
print("outfit-only zh =>", r3[0][:160])
assert r3[0] != "(none)"
r4 = loader.load(pose="none", outfit="none", scene="none", angle="none", top_opacity="0 opaque", bottom_opacity="0 opaque", full_opacity="0 opaque", use_chinese=False)
print("both-none =>", r4[0])
assert r4[0] == "(none)"
r5 = loader.load(pose="none", outfit="none", scene="none", angle="none", top_opacity="0 opaque", bottom_opacity="0 opaque", full_opacity="0 opaque", random_pose=True, random_outfit=True, random_scene=True, random_angle=True, use_chinese=False)
print("all-random =>", r5[0][:220])
assert r5[0] != "(none)"
r5b = loader.load(pose="none", outfit="none", scene="none", angle="none", top_opacity="0 opaque", bottom_opacity="0 opaque", full_opacity="0 opaque", random_pose=True, random_outfit=True, random_scene=True, random_angle=True, use_chinese=False)
print("all-random-2 =>", r5b[0][:220])
a = nodes.PromptAssembler().assemble(pose_prompt=r[0], outfit_prompt="", scene="dark bedroom", lighting="candlelight", camera="", quality="8K masterpiece", negative="cartoon, watermark")
print("positive =>", a[0][:180])
print("negative =>", a[1])
print("SELF-CHECK OK")
