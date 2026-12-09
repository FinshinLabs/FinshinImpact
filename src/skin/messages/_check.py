"""检查进度窗文案"""

from ._dialog import DialogMessage


class CheckMessage:
    """检查进度窗文案

    - 覆盖进度表行、通道名、轮次文案、探测错误与面板日志
    - 轮专属文案按 VERIFY_ / ADVICE_ 前缀分组
    """

    # 用：两轮表格的表尾行名
    ROW_LOCAL = "本地配置"
    ROW_ADVICE = "检查结论"

    # 用：链路状态里的直连称谓
    VIA_DIRECT = "直连"

    # 用：未被单独探测的通道行绿色带过（前级已通/定案陪跑）
    SKIP = "跳过（前级已连通）"

    # 用：通道行成败句模板与两态
    REACH = "{via}：{state}"
    REACH_OK = "可达"
    REACH_FAIL = "不可用"

    # 用：结论行成功句——两轮同款
    ADVICE_OK = "已找到可用通道"

    # 用：ui/_dialogs/_check.py 验证回调原地转绿的短句
    VERIFIED_OK = "配置验证通过"

    # 用：检查自身异常兜底句，原文与堆栈只进日志
    SELF_CRASH = "检查异常，详情见日志"

    # 用：utils/check/_advice.py 网页正文洗不出文字时的行上提示，原文只进日志
    WEB_PAGE_EMPTY = "接口返回了网页，详情见日志"

    # 用：ui/_dialogs/_table.py 进行中行独立计时后缀（已测秒/预算秒）
    COUNTDOWN = "检测中 {n}/{budget}s"

    # 用：本地配置行——类型校验全过
    VERIFY_LOCAL_OK = "全部通过"

    # 用：本地配置行——存在本地校验失败项，明细靠字段标红承载
    VERIFY_LOCAL_FAIL = "{n} 项未通过，详见标红字段"

    # 用：结论行失败汇总——表格走 HTML 渲染，多行明细会被吞，只留一句计数
    VERIFY_ADVICE_FAIL = "{n} 项配置异常"

    # 用：bot/_managers token 探测失败的致命弹窗，确认后退出重开选窗编辑
    TOKEN_FATAL = (
        "Token 无效，无法启动\n请退出后重新打开程序\n在选择窗编辑该实例更换 Token"
    )

    # 用：校验发起（reason 为启动时/保存时/复验时），debug 级，出窗即已说明在校验
    VERIFY_START = "正在校验配置（{reason}）"

    # 用：免测轮的收尾句，未发探测包故不记用时（面板可见）
    LOCAL_ONLY = "本地校验完成"

    # 用：VERIFY_START 的三个触发原因
    REASON_START = "启动时"
    REASON_SAVE = "保存时"
    REASON_RECHECK = "复验时"

    # 用：bot/_managers/_settings.py 与 utils/check/_diagnose.py 首轮全不通后的重测提示
    RETRY_HEAD = "首轮全部不通，正在自动重测一轮"

    # 用：bot/_main.py 主窗就绪时的启动用时反馈（面板可见，等待有回音）
    READY_COST = "主程序就绪耗时 {cost:.1f}s"

    # 用：联网轮收尾的整轮用时（面板可见，免测轮一个包没发不记用时）
    ROUND_COST = "连通校验耗时 {cost:.1f}s"

    # 用：字段级失败的日志句
    FAIL = "校验失败：{fields}"

    # 用：校验通过后的真正落盘（文案避"配置"与结果词，归 💾）
    WRITTEN = "新值已写入磁盘"

    # 用：落盘失败的面板日志与提示（面板与日志同一句）
    WRITE_FAILED = "配置写入失败: {err}"

    # 用：配置已写盘但订阅应用失败，留待关闭面板重试
    CONFIG_APPLY_FAILED = (
        f"配置已写入，但应用失败，「{DialogMessage.BTN_CLOSE_PANEL}」时会重试"
    )

    # 用：配置与诊断入口未就绪时的门控提示
    NOT_READY = "配置尚未就绪，稍后再试"

    # 用：面板单行日志：启动校验未出结论时点诊断的拦截
    STARTUP_BUSY = "启动校验进行中，网络诊断稍后再试"

    # 用：面板单行日志：他轮在途时开新轮的拦截（唯一窗互斥守卫）
    BUSY = "已有检查正在进行，请稍候再试"

    # 用：面板单行日志：保存流点"取消"，候选作废未落盘
    VERIFY_ABORTED = "已取消本次校验，候选配置未落盘"

    # 用：复验流点"取消"，无候选，仅中止后台轮
    VERIFY_STOPPED = "已取消本次校验"
