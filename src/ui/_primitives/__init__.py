"""视图公共件门面

- 代发构造工厂、按钮装配件、自绘件、循环滚动的长文案标签、布局边距与窗层序工具
- 代发弹窗基类、关闭策略、转圈动画帧推进助手与版本清单配正文两栏
"""

from ._buttons import (
    ButtonBar as ButtonBar,
    ButtonSpec as ButtonSpec,
)
from ._check import TickedCheckBox as TickedCheckBox
from ._dialog import (
    BaseDialog as BaseDialog,
    ClosePolicy as ClosePolicy,
)
from ._factory import (
    fill_combo as fill_combo,
    make_button as make_button,
    make_combo as make_combo,
)
from ._frames import advance_frame as advance_frame
from ._layout import (
    clear_layout as clear_layout,
    make_scroller as make_scroller,
    set_margins as set_margins,
)
from ._list import ThemedList as ThemedList
from ._marquee import MarqueeLabel as MarqueeLabel
from ._release_panes import (
    PaneEntry as PaneEntry,
    ReleasePanes as ReleasePanes,
)
from ._search_list import (
    SearchList as SearchList,
    SearchRow as SearchRow,
)
from ._versions_dialog import VersionsDialog as VersionsDialog
from ._stack import (
    bring_front as bring_front,
    follow_above as follow_above,
)
