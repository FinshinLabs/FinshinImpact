"""仓形状分节与仓族判据的单元测试

- 现仓六只零硬性，避免白名单与现码脱节
- 临时坏仓逐个触发包根白名单、抽屉下划线、assets 放 Python 文件与包根 __init__.py 写代码等硬性
- 适配器根上 features/ 与普通名实现件按白名单挡下
"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from _style_checks import SECTIONS, ImportGraph, load_files, run_checks

_ROOT = Path(__file__).resolve().parent.parent.parent

_DECL = '[tool.setuptools]\npackage-dir = {{ "{pkg}" = "src" }}\n'
_INIT = '"""包门面"""\n'


def _shape_findings(root: Path, targets: tuple[str, ...]) -> list[str]:
    """在给定树里跑全量检查，只取仓形状分节条目"""
    files = load_files(root, [root / target for target in targets])
    findings = run_checks(files, ImportGraph(files))
    return [
        f"{item.rel}: {item.message}" for item in findings if item.section == "仓形状"
    ]


def _write(root: Path, rel: str, body: str) -> None:
    """按相对路径落一份样张"""
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")


class TestRealRepos(unittest.TestCase):
    """现仓零硬性"""

    def test_six_mounted_repos_have_hard_free_shape(self) -> None:
        """整棵 finshin 下的已挂载仓包根都在白名单内"""
        files = load_files(_ROOT, [_ROOT / "finshin"])
        findings = run_checks(files, ImportGraph(files))
        hard = [
            f"{item.rel}: {item.message}"
            for item in findings
            if item.section == "仓形状" and item.hard
        ]
        self.assertEqual(hard, [])


class TestViolations(unittest.TestCase):
    """四类硬性逐类覆盖"""

    def setUp(self) -> None:
        """铺一棵只带样张的临时树"""
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.root = Path(holder.name)

    def test_plugin_root_outside_allowlist(self) -> None:
        """白名单外写 plugin.py 即命中"""
        repo = "finshin/bundled/probe"
        _write(
            self.root,
            f"{repo}/pyproject.toml",
            _DECL.format(pkg="finshin_bundled_probe"),
        )
        _write(self.root, f"{repo}/src/__init__.py", _INIT)
        _write(self.root, f"{repo}/src/plugin.py", '"""旧入口"""\n')
        hits = _shape_findings(self.root, ("finshin",))
        self.assertTrue(any("白名单外条目 plugin.py" in hit for hit in hits), hits)

    def test_drawer_entry_keeps_underscore(self) -> None:
        """抽屉内文件带下划线即命中"""
        repo = "finshin/bundled/probe"
        _write(
            self.root,
            f"{repo}/pyproject.toml",
            _DECL.format(pkg="finshin_bundled_probe"),
        )
        _write(self.root, f"{repo}/src/__init__.py", _INIT)
        _write(self.root, f"{repo}/src/_internal/__init__.py", _INIT)
        _write(self.root, f"{repo}/src/_internal/_commands.py", '"""旧文件"""\n')
        hits = _shape_findings(self.root, ("finshin",))
        self.assertTrue(any("_commands.py 带下划线前缀" in hit for hit in hits), hits)

    def test_assets_rejects_python_files(self) -> None:
        """assets 放 .py 即命中"""
        repo = "finshin/bundled/probe"
        _write(
            self.root,
            f"{repo}/pyproject.toml",
            _DECL.format(pkg="finshin_bundled_probe"),
        )
        _write(self.root, f"{repo}/src/__init__.py", _INIT)
        _write(self.root, f"{repo}/src/assets/helper.py", '"""资源目录里的代码"""\n')
        hits = _shape_findings(self.root, ("finshin",))
        self.assertTrue(any("assets 不得放 Python 文件" in hit for hit in hits), hits)

    def test_adapter_features_dir_rejected(self) -> None:
        """适配器根上 features/ 按白名单挡下"""
        repo = "finshin/adapter/probe"
        _write(
            self.root,
            f"{repo}/pyproject.toml",
            _DECL.format(pkg="finshin_adapter_probe"),
        )
        _write(self.root, f"{repo}/src/__init__.py", _INIT)
        _write(self.root, f"{repo}/src/features/__init__.py", _INIT)
        hits = _shape_findings(self.root, ("finshin",))
        self.assertTrue(any("白名单外条目 features" in hit for hit in hits), hits)

    def test_plugin_core_dir_rejected(self) -> None:
        """插件根上 core/ 按白名单挡下"""
        repo = "finshin/bundled/probe"
        _write(
            self.root,
            f"{repo}/pyproject.toml",
            _DECL.format(pkg="finshin_bundled_probe"),
        )
        _write(self.root, f"{repo}/src/__init__.py", _INIT)
        _write(self.root, f"{repo}/src/core/__init__.py", _INIT)
        hits = _shape_findings(self.root, ("finshin",))
        self.assertTrue(any("白名单外条目 core" in hit for hit in hits), hits)

    def test_plugin_migration_dir_allowed(self) -> None:
        """插件根上的迁移目录在白名单内"""
        repo = "finshin/bundled/probe"
        _write(
            self.root,
            f"{repo}/pyproject.toml",
            _DECL.format(pkg="finshin_bundled_probe"),
        )
        _write(self.root, f"{repo}/src/__init__.py", _INIT)
        _write(self.root, f"{repo}/src/migration/__init__.py", _INIT)
        hits = _shape_findings(self.root, ("finshin",))
        self.assertFalse(any("migration" in hit for hit in hits), hits)

    def test_init_with_code_rejected(self) -> None:
        """包根 __init__.py 写导入即命中"""
        repo = "finshin/bundled/probe"
        _write(
            self.root,
            f"{repo}/pyproject.toml",
            _DECL.format(pkg="finshin_bundled_probe"),
        )
        _write(self.root, f"{repo}/src/__init__.py", '"""包门面"""\nimport os\n')
        hits = _shape_findings(self.root, ("finshin",))
        self.assertTrue(any("只许 docstring" in hit for hit in hits), hits)


class TestSectionRegistered(unittest.TestCase):
    """分节名与登记表对齐"""

    def test_section_name_registered(self) -> None:
        """仓形状排在分节表末位"""
        self.assertEqual(SECTIONS[-1], "仓形状")
