"""转圈动画

- 按帧序循环更新标签
"""

from PySide6.QtWidgets import QLabel


def advance_frame(frames: str, index: int, spinner: QLabel) -> int:
    """显示下一帧并返回新序号"""
    index = (index + 1) % len(frames)
    spinner.setText(frames[index])
    return index
