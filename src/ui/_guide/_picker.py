"""实例选择窗口

- 引导期选择、编辑或新建实例
- 环境维护菜单管本机，不受选中限制
"""

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QListWidgetItem,
    QPushButton,
    QVBoxLayout,
)

from services.profile_store import delete_profile, list_profiles, touch_profile
from skin.messages import PickerMessage
from skin.qss import build_bootstrap_qss
from skin.theme import PICKER, ButtonSize, ButtonStyle
from system.instance_lock import is_instance_running

from .._lifecycle import ensure_app
from .._primitives import BaseDialog, ThemedList, make_button
from ._form import EditProfileDialog, NewProfileDialog
from ._maintain import open_maintain_menu
from ._panel import MODE_EDIT, open_panel
from ._popup import confirm_popup, show_popup

# Qt 自定义数据角色，列表项各挂各的数据
_ROLE_CODE = 0x0100  # Qt.UserRole，列表项挂身份码
_ROLE_REMARK = 0x0101  # 列表项挂备注名

# 实例运行态重探间隔，毫秒
_RUNNING_PROBE_MS = 1000


def label_of(code: str, remark: str) -> str:
    """实例显示名

    - 有备注时在备注后用全角括号标出身份码
    """
    return f"{remark}（{code}）" if remark else code


def _run_sync(button: QPushButton, dialog: "_ProfilePickerDialog") -> None:
    """弹出全局环境维护菜单

    - 菜单里的同步作用于全实例共用的 runtime 依赖层
    """
    open_maintain_menu(button, dialog)


class _ProfilePickerDialog(BaseDialog):
    """实例选择窗

    - 列已有实例，可启动、编辑或转入新建
    """

    def __init__(self) -> None:
        super().__init__(title=PickerMessage.TITLE)
        self.code = ""
        self._build()

    def _build(self) -> None:
        """装配控件"""
        self.setStyleSheet(build_bootstrap_qss())
        self.resize(PICKER.width, PICKER.height)
        self.setMinimumSize(PICKER.min_width, PICKER.min_height)

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(PickerMessage.HINT))

        self._list = ThemedList()
        self._list.itemDoubleClicked.connect(lambda _: self._on_start())
        layout.addWidget(self._list)

        buttons = QHBoxLayout()
        new_btn = make_button(PickerMessage.BTN_NEW, ButtonStyle.OUTLINE)
        new_btn.clicked.connect(self._on_new)
        self._edit_btn = make_button(PickerMessage.BTN_EDIT, ButtonStyle.OUTLINE)
        self._edit_btn.clicked.connect(self._on_edit)
        self._delete_btn = make_button(PickerMessage.BTN_DELETE, ButtonStyle.DANGER)
        self._delete_btn.clicked.connect(self._on_delete)

        self._plugin_btn = make_button(PickerMessage.BTN_PLUGINS, ButtonStyle.OUTLINE)
        self._plugin_btn.clicked.connect(self._on_plugins)

        sync_btn = make_button(PickerMessage.BTN_SYNC, ButtonStyle.OUTLINE)
        sync_btn.clicked.connect(lambda: _run_sync(sync_btn, self))

        # 首个入布局的按钮默认成自动默认钮，Enter会被新建抢答，显式定归启动
        self._start_btn = make_button(
            PickerMessage.BTN_START,
            ButtonStyle.PRIMARY,
            size=ButtonSize.LARGE,
            default=True,
        )
        self._start_btn.clicked.connect(self._on_start)

        # 实例级动作空选一律置灰
        # 环境维护管的是本机共用的一层，不受此限
        self._list.enable_on_selection((self._start_btn,))
        self._list.currentItemChanged.connect(lambda *_: self._sync_action_state())

        # 实例可能在窗开着时启停，定时重探才能自动恢复或重新置灰
        self._probe_timer = QTimer(self)
        self._probe_timer.setInterval(_RUNNING_PROBE_MS)
        self._probe_timer.timeout.connect(self._sync_action_state)
        self._probe_timer.start()
        self.finished.connect(lambda _: self._probe_timer.stop())

        # 左组改实例、右组走动作，中间拉伸拉开两组语义
        buttons.addWidget(new_btn)
        buttons.addWidget(self._edit_btn)
        buttons.addWidget(self._delete_btn)
        buttons.addStretch()
        buttons.addWidget(self._plugin_btn)
        buttons.addWidget(sync_btn)
        buttons.addWidget(self._start_btn)
        layout.addLayout(buttons)

        self._reload()

    def _reload(self) -> None:
        """重建实例列表并默认选中首行"""
        self._list.clear()
        for code, remark in list_profiles():
            item = QListWidgetItem(label_of(code, remark))
            item.setData(_ROLE_CODE, code)
            item.setData(_ROLE_REMARK, remark)
            self._list.addItem(item)
        if self._list.count():
            self._list.setCurrentRow(0)
        self._sync_action_state()

    def _selected(self) -> tuple[str, str]:
        """取当前选中实例的身份码与备注名"""
        item = self._list.currentItem()
        if not item:
            return "", ""
        return item.data(_ROLE_CODE), item.data(_ROLE_REMARK)

    def _sync_action_state(self) -> None:
        """按选中与实例运行态刷新编辑、删除与插件设置

        - 选中实例正在运行就把这三个入口置灰
        """
        code, _ = self._selected()
        running = bool(code) and is_instance_running(code)
        for button in (self._edit_btn, self._delete_btn, self._plugin_btn):
            button.setEnabled(bool(code) and not running)

    def _blocked_by_running(self) -> bool:
        """选中实例在跑时提示并刷新按钮

        - 每次动作前重探，防按钮状态过期
        """
        code, _ = self._selected()
        if not code or not is_instance_running(code):
            return False
        show_popup(self.windowTitle(), PickerMessage.RUNNING, parent=self)
        self._sync_action_state()
        return True

    def _on_start(self) -> None:
        """启动选中实例"""
        self.code, _ = self._selected()
        if self.code:
            touch_profile(self.code)
            self.accept()

    def _on_plugins(self) -> None:
        """打开选中实例的插件面板"""
        code, _ = self._selected()
        if not code or self._blocked_by_running():
            return

        open_panel(code, mode=MODE_EDIT, parent=self)

    def _on_new(self) -> None:
        """转入新建窗

        - 建成后刷新列表并选中新实例
        """
        dialog = NewProfileDialog(self)
        if dialog.exec() and dialog.code:
            self._reload()
            self._select_code(dialog.code)

    def _on_edit(self) -> None:
        """编辑选中实例

        - 改完刷新列表并保持选中
        """
        code, remark = self._selected()
        if not code or self._blocked_by_running():
            return
        dialog = EditProfileDialog(code, remark, self)
        if dialog.exec() and dialog.code:
            self._reload()
            self._select_code(dialog.code)

    def _on_delete(self) -> None:
        """删除选中实例

        - 确认后才动手，删完刷新列表
        """
        code, remark = self._selected()
        if not code or self._blocked_by_running():
            return

        label = label_of(code, remark)
        if not confirm_popup(
            self.windowTitle(), PickerMessage.DELETE_CONFIRM.format(label=label), self
        ):
            return

        # 确认期间实例可能已启动，动手前再探一次
        if self._blocked_by_running():
            return

        # 删后复查目录仍在即失败，多见于文件仍被其他进程占用
        if not delete_profile(code):
            show_popup(self.windowTitle(), PickerMessage.DELETE_FAIL, parent=self)
            return
        self._reload()

    def _select_code(self, code: str) -> None:
        """按身份码定位并选中列表行"""
        for row in range(self._list.count()):
            if self._list.item(row).data(_ROLE_CODE) == code:
                self._list.setCurrentRow(row)
                return


def pick_profile() -> str:
    """选择或新建实例身份

    - 返回身份码，用户取消返回空串
    - 开窗前先保证应用实例在场并挂好图标
    """
    ensure_app()
    dialog = _ProfilePickerDialog()
    return dialog.code if dialog.exec() else ""
