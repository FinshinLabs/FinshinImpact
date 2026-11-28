"""网络探测共享引擎

- 进度表协议键与首帧铺表
- 结论行帧与终态判定
- 候选通道与探测预算由适配器的检查计划交出
"""

from typing import Any

from finshin_sdk.contracts import ConnectionPlan, RowStatus
from skin.messages import CheckMessage

# 进度帧专有态，接口包的终态里没有这一档
CHECKING = "checking"


class RowId:
    """进度表行协议串

    - 平台通道行的 id 由适配器计划自带，本体只认本地校验与结论两行
    """

    LOCAL = "local"
    ADVICE = "advice"


class FrameKey:
    """进度帧的键协议"""

    ROWS = "rows"
    HEAD = "head"
    BROKEN = "broken"


def opening_rows(
    plan: ConnectionPlan, local_frame: dict | None = None
) -> list[dict[str, Any]]:
    """生成检查轮整表首帧

    - 计划里的通道行标为检测中，缺席与去重行按计划直接给终态
    - 给本地校验结果才出本地行，诊断那一轮走的就是这一档
    - 结论行恒在表尾
    """
    channels = {channel.row_id: channel for channel in plan.channels}
    rows: list[dict[str, Any]] = []
    for row in plan.rows:
        item: dict[str, Any] = {
            "id": row.row_id,
            "title": row.title,
            "status": row.status,
            "detail": row.detail,
        }
        channel = channels.get(row.row_id)
        if channel is not None:
            item["status"] = CHECKING
            item["budget"] = int(channel.budget)
        rows.append(item)
    if local_frame is not None:
        rows.append(local_frame)
    rows.append(_advice_row(RowStatus.PENDING))
    return rows


def verify_skeleton() -> list[dict]:
    """校验轮的等待态占位表

    - 计划未到时只铺本地与结论两行，首个整表帧到即换真表
    """
    return [
        {
            "id": RowId.LOCAL,
            "title": CheckMessage.ROW_LOCAL,
            "status": RowStatus.PENDING,
            "detail": "",
        },
        _advice_row(RowStatus.PENDING),
    ]


def probe_skeleton() -> list[dict]:
    """诊断轮的等待态占位表

    - 诊断不跑本地校验，首帧到即换真表
    """
    return [_advice_row(RowStatus.PENDING)]


def advice_frame(passed: bool, detail: str) -> dict[str, Any]:
    """结论行的终态帧

    - 通过走 OK，未通过走 FAIL
    """
    return {
        "id": RowId.ADVICE,
        "status": RowStatus.OK if passed else RowStatus.FAIL,
        "detail": detail,
    }


def is_conclusion(frame: dict[str, Any]) -> bool:
    """结论帧判定

    - 结论行状态到终态即整轮收口
    """
    return frame.get("id") == RowId.ADVICE and frame.get("status") in (
        RowStatus.OK,
        RowStatus.FAIL,
    )


def _advice_row(status: str, *, detail: str = "") -> dict[str, Any]:
    """结论行的整表内帧

    - 带行标题，供铺表与等待态占位
    """
    return {
        "id": RowId.ADVICE,
        "title": CheckMessage.ROW_ADVICE,
        "status": status,
        "detail": detail,
    }
