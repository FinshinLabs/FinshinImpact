"""TOML 文本词法常量

- bare key 字符集与 basic string 单字符转义
- 配置写盘与迁移渲染共用这一份
"""

import re

# TOML bare key 字符集，集外的键名与表头段名一律加双引号
BARE_KEY = re.compile(r"[A-Za-z0-9_-]+")

# basic string 的单字符转义，表外控制符走 \u00XX
STRING_ESCAPES = {
    '"': '\\"',
    "\\": "\\\\",
    "\b": "\\b",
    "\t": "\\t",
    "\n": "\\n",
    "\f": "\\f",
    "\r": "\\r",
}
