"""AI 对话话术"""


class ChatMessage:
    """AI 对话话术

    - 对话异常、私聊门槛与历史记录回执
    """

    # 用：bundled.ai.services._worker 流式应答失败
    AI_UNAVAILABLE = "AI 对话服务暂不可用"

    # 用：bundled.ai.services._worker 上下文超限
    AI_CONTEXT_OVERFLOW = "这段内容太长，连同人设已超出上下文上限，请缩短后再发"

    # 用：bundled.ai.handlers._ai_chat 私聊门槛回执
    CHAT_PRIVATE_DENIED = "私聊要主人或管理员，群里 @我 或说触发词就能聊"

    # 用：bundled.ai.handlers._history 无历史记录
    HISTORY_EMPTY = "暂无历史记录"

    # 用：bundled.ai.handlers._history 历史记录文件说明
    HISTORY_CAPTION = "📄 这是您最近的对话历史记录"

    # 用：bundled.ai.handlers._history 记忆清除回执
    HISTORY_MEMORY_CLEARED = "记忆清除成功"
