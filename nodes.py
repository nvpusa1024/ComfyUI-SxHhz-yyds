# -*- coding: utf-8 -*-
"""
ComfyUI-SxHhz-yyds 节点定义
Krea2 提示词预设: 姿势+服装+场景+角度融合节点 (含不透明度滑块与随机开关)
节点名称: kuaibo
"""

from __future__ import annotations

import json
import os
import random

_ROOT = os.path.dirname(os.path.abspath(__file__))
POSESDIR = os.path.join(_ROOT, "presets", "poses")
OUTFITSDIR = os.path.join(_ROOT, "presets", "outfits")
SCENESDIR = os.path.join(_ROOT, "presets", "scenes")
ANGLESDIR = os.path.join(_ROOT, "presets", "angles")
os.makedirs(POSESDIR, exist_ok=True)
os.makedirs(OUTFITSDIR, exist_ok=True)
os.makedirs(SCENESDIR, exist_ok=True)
os.makedirs(ANGLESDIR, exist_ok=True)


def _load_group_dir(folder):
    groups = {}
    if not os.path.isdir(folder):
        return groups
    for fn in sorted(os.listdir(folder)):
        if not fn.lower().endswith(".json"):
            continue
        path = os.path.join(folder, fn)
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            continue
        groups[fn[:-5]] = data
    return groups


def _list_groups(folder):
    return list(_load_group_dir(folder).keys())


def _get_items(group_folder, group_name):
    groups = _load_group_dir(group_folder)
    if group_name not in groups:
        return []
    items = groups[group_name].get("items", {})
    result = []
    for key, val in items.items():
        if isinstance(val, dict):
            result.append((key, val.get("zh", ""), val.get("en", "")))
        else:
            result.append((key, str(val), ""))
    return result


_OPAQUE_LEVELS = ["0 opaque", "1 faint", "2 half", "3 clear", "4 extreme", "5 nude"]

_OPAQUE_MODIFIERS = {
    0: "",
    1: "fabric slightly see-through, faintly revealing skin silhouette",
    2: "fabric semi-transparent, underwear silhouette faintly visible",
    3: "fabric clearly see-through, underwear clearly visible",
    4: "fabric extremely see-through, skin largely visible",
    5: "clothing completely transparent, this body part fully nude",
}

_PART_EN = {"top": "top clothing", "bottom": "bottom clothing", "full": "full outfit"}

_CN_PART = {"top": "upper", "bottom": "lower", "full": "full"}
_CN_DESC = ["opaque", "faint", "half", "clear", "extreme", "nude"]


def _opacity_clause(part, level):
    try:
        lv = int(level)
    except Exception:
        lv = 0
    lv = max(0, min(5, lv))
    mod = _OPAQUE_MODIFIERS.get(lv, "")
    if not mod:
        return ""
    part_en = _PART_EN.get(part, part)
    if lv == 5:
        return "%s removed, this part fully nude" % part_en
    return "%s: %s" % (part_en, mod)


def _build_preset_choices(preset_dir):
    groups = _load_group_dir(preset_dir)
    choices = []
    for gname, gdata in groups.items():
        gtitle = gdata.get("name", gname)
        items = gdata.get("items", {})
        for key in items.keys():
            zh = items[key].get("zh", "") if isinstance(items[key], dict) else str(items[key])
            choices.append("%s / %s" % (gtitle, zh))
    return choices


POSE_CHOICES = _build_preset_choices(POSESDIR)
OUTFIT_CHOICES = _build_preset_choices(OUTFITSDIR)
SCENE_CHOICES = _build_preset_choices(SCENESDIR)
ANGLE_CHOICES = _build_preset_choices(ANGLESDIR)


def _parse_choice(choice, preset_dir):
    if not choice or "/" not in choice:
        return None
    gtitle = choice.split(" / ", 1)[0].strip()
    groups = _load_group_dir(preset_dir)
    gname = None
    for kn, kd in groups.items():
        if kd.get("name") == gtitle:
            gname = kn
            break
    if gname is None:
        for kn in groups.keys():
            if kn in gtitle:
                gname = kn
                break
    if gname is None:
        return None
    items = groups[gname].get("items", {})
    item_zh = choice.split(" / ", 1)[1].strip()
    for key, val in items.items():
        if isinstance(val, dict) and val.get("zh") == item_zh:
            return (gname, key, val)
    if item_zh in items:
        return (gname, item_zh, items[item_zh])
    if items:
        first_key = list(items.keys())[0]
        return (gname, first_key, items[first_key])
    return None


def _random_choice(preset_dir):
    groups = _load_group_dir(preset_dir)
    if not groups:
        return None
    gname = random.choice(list(groups.keys()))
    items = groups[gname].get("items", {})
    if not items:
        return None
    key = random.choice(list(items.keys()))
    val = items[key]
    return (gname, key, val)


def _level_of(widget_val):
    s = str(widget_val).strip()
    for ch in s:
        if ch.isdigit():
            return int(ch)
    return 0


def _opacity_extra_en(top_lv, bot_lv, full_lv):
    extra = []
    for part, lv in (("top", top_lv), ("bottom", bot_lv), ("full", full_lv)):
        clause = _opacity_clause(part, lv)
        if clause:
            extra.append(clause)
    return ", ".join(extra)


def _opacity_extra_zh(top_lv, bot_lv, full_lv):
    extra = []
    for part, lv in (("top", top_lv), ("bottom", bot_lv), ("full", full_lv)):
        if lv > 0:
            extra.append("%s:%s" % (_CN_PART[part], _CN_DESC[lv]))
    return ", ".join(extra)


class PoseOutfitPresetLoader:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "pose": (["none"] + POSE_CHOICES, {"default": "none", "tooltip": "select pose, none to skip"}),
                "outfit": (["none"] + OUTFIT_CHOICES, {"default": "none", "tooltip": "select outfit, none to skip"}),
                "scene": (["none"] + SCENE_CHOICES, {"default": "none", "tooltip": "select scene, none to skip"}),
                "angle": (["none"] + ANGLE_CHOICES, {"default": "none", "tooltip": "select camera angle, none to skip"}),
                "top_opacity": (_OPAQUE_LEVELS, {"default": "0 opaque", "tooltip": "top opacity 0-5, 0=unchanged, 5=nude"}),
                "bottom_opacity": (_OPAQUE_LEVELS, {"default": "0 opaque", "tooltip": "bottom opacity 0-5, 0=unchanged, 5=nude"}),
                "full_opacity": (_OPAQUE_LEVELS, {"default": "0 opaque", "tooltip": "full opacity 0-5, 0=unchanged, 5=nude"}),
                "random_pose": ("BOOLEAN", {"default": False, "tooltip": "randomly pick a pose, overrides pose selection"}),
                "random_outfit": ("BOOLEAN", {"default": False, "tooltip": "randomly pick an outfit, overrides outfit selection"}),
                "random_scene": ("BOOLEAN", {"default": False, "tooltip": "randomly pick a scene, overrides scene selection"}),
                "random_angle": ("BOOLEAN", {"default": False, "tooltip": "randomly pick an angle, overrides angle selection"}),
                "use_chinese": ("BOOLEAN", {"default": False, "tooltip": "output Chinese"}),
            }
        }

    RETURN_TYPES = ("STRING", "STRING")
    RETURN_NAMES = ("prompt_en", "prompt_zh")
    FUNCTION = "load"
    CATEGORY = "SxHhz/Krea2"
    DESCRIPTION = "Combined pose + outfit + scene + angle preset loader, either selectable as none, with 3 opacity sliders and random switches"

    def load(self, pose="none", outfit="none", scene="none", angle="none",
             top_opacity="0 opaque", bottom_opacity="0 opaque", full_opacity="0 opaque",
             random_pose=False, random_outfit=False, random_scene=False, random_angle=False,
             use_chinese=False):
        pose_en = ""
        pose_zh = ""
        if random_pose:
            p = _random_choice(POSESDIR)
        else:
            p = _parse_choice(pose, POSESDIR) if pose and pose != "none" else None
        if p:
            _, _, pval = p
            pose_en = pval.get("en", "") if isinstance(pval, dict) else str(pval)
            pose_zh = (pval.get("zh_desc") or pval.get("zh", p[1])) if isinstance(pval, dict) else str(pval)
        outfit_en = ""
        outfit_zh = ""
        if random_outfit:
            o = _random_choice(OUTFITSDIR)
        else:
            o = _parse_choice(outfit, OUTFITSDIR) if outfit and outfit != "none" else None
        if o:
            _, _, oval = o
            base_en = oval.get("en", "") if isinstance(oval, dict) else str(oval)
            base_zh = (oval.get("zh_desc") or oval.get("zh", o[1])) if isinstance(oval, dict) else str(oval)
            top_lv = _level_of(top_opacity)
            bot_lv = _level_of(bottom_opacity)
            full_lv = _level_of(full_opacity)
            extra_en = _opacity_extra_en(top_lv, bot_lv, full_lv)
            outfit_en = base_en + (", " + extra_en if extra_en else "")
            extra_zh = _opacity_extra_zh(top_lv, bot_lv, full_lv)
            outfit_zh = base_zh + ("; " + extra_zh if extra_zh else "")
        scene_en = ""
        scene_zh = ""
        if random_scene:
            s = _random_choice(SCENESDIR)
        else:
            s = _parse_choice(scene, SCENESDIR) if scene and scene != "none" else None
        if s:
            _, _, sval = s
            scene_en = sval.get("en", "") if isinstance(sval, dict) else str(sval)
            scene_zh = (sval.get("zh_desc") or sval.get("zh", s[1])) if isinstance(sval, dict) else str(sval)
        angle_en = ""
        angle_zh = ""
        if random_angle:
            a = _random_choice(ANGLESDIR)
        else:
            a = _parse_choice(angle, ANGLESDIR) if angle and angle != "none" else None
        if a:
            _, _, aval = a
            angle_en = aval.get("en", "") if isinstance(aval, dict) else str(aval)
            angle_zh = (aval.get("zh_desc") or aval.get("zh", a[1])) if isinstance(aval, dict) else str(aval)
        parts_en = [p for p in (pose_en, outfit_en, scene_en, angle_en) if p]
        parts_zh = [p for p in (pose_zh, outfit_zh, scene_zh, angle_zh) if p]
        prompt_en = ", ".join(parts_en) if parts_en else "(none)"
        prompt_zh = ", ".join(parts_zh) if parts_zh else "(none)"
        primary = prompt_zh if use_chinese else prompt_en
        other = prompt_en if use_chinese else prompt_zh
        return (primary, other)


class PromptAssembler:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "pose_prompt": ("STRING", {"multiline": True, "default": "", "tooltip": "pose prompt"}),
                "outfit_prompt": ("STRING", {"multiline": True, "default": "", "tooltip": "outfit prompt"}),
            },
            "optional": {
                "scene": ("STRING", {"multiline": True, "default": "", "tooltip": "scene"}),
                "lighting": ("STRING", {"multiline": True, "default": "", "tooltip": "lighting"}),
                "camera": ("STRING", {"multiline": True, "default": "cinematic, 85mm lens, shallow depth of field", "tooltip": "camera"}),
                "quality": ("STRING", {"multiline": True, "default": "highly detailed, 8K, masterpiece, photorealistic", "tooltip": "quality"}),
                "negative": ("STRING", {"multiline": True, "default": "cartoon, illustration, overexposed, watermark, distorted limbs, extra fingers", "tooltip": "negative"}),
            },
        }

    RETURN_TYPES = ("STRING", "STRING")
    RETURN_NAMES = ("positive", "negative")
    FUNCTION = "assemble"
    CATEGORY = "SxHhz/Krea2"
    DESCRIPTION = "Assemble pose + outfit + scene + camera + quality into full Krea2 prompt"

    def assemble(self, pose_prompt, outfit_prompt, scene="", lighting="",
                 camera="cinematic, 85mm lens, shallow depth of field",
                 quality="highly detailed, 8K, masterpiece, photorealistic",
                 negative="cartoon, illustration, overexposed, watermark, distorted limbs, extra fingers"):
        parts = [pose_prompt, outfit_prompt, scene, lighting, camera, quality]
        positive = ", ".join([p.strip() for p in parts if p and p.strip()])
        return (positive, negative.strip())


NODE_CLASS_MAPPINGS = {
    "SxHhz_kuaibo": PoseOutfitPresetLoader,
    "SxHhz_PromptAssembler": PromptAssembler,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "SxHhz_kuaibo": "kuaibo",
    "SxHhz_PromptAssembler": "Krea2 Prompt Assembler",
}

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS"]
