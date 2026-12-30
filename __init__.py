# -*- coding: utf-8 -*-
"""
ComfyUI-SxHhz-yyds
Krea2 提示词预设插件 (姿势+服装融合节点, 含不透明度滑块)

安装:
  1. 把整个文件夹复制到 ComfyUI/custom_nodes/
  2. 重启 ComfyUI
  3. 在工作流中搜索 "SxHhz" 找到节点
"""

from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger("ComfyUI-SxHhz-yyds")
logger.propagate = False
if not logger.handlers:
    _handler = logging.StreamHandler()
    _handler.setFormatter(logging.Formatter("[SxHhz-yyds] %(message)s"))
    logger.addHandler(_handler)
logger.setLevel(logging.INFO)

NODE_CLASS_MAPPINGS: dict[str, Any] = {}
NODE_DISPLAY_NAME_MAPPINGS: dict[str, str] = {}

try:
    from .nodes import NODE_CLASS_MAPPINGS as _NCM
    from .nodes import NODE_DISPLAY_NAME_MAPPINGS as _NDM

    NODE_CLASS_MAPPINGS.update(_NCM)
    NODE_DISPLAY_NAME_MAPPINGS.update(_NDM)
    logger.info("已注册 %d 个节点: %s", len(NODE_CLASS_MAPPINGS), list(NODE_CLASS_MAPPINGS.keys()))
except Exception as exc:
    logger.error("注册节点失败: %s", exc, exc_info=True)

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS"]
__version__ = "1.0.0"
