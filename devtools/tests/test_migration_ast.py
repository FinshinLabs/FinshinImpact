"""迁移目录导入范围用例

- 一条用例按 `**/src/migration` 通扫在场的迁移根，缺目录即空表
- 版本脚本只许标准库、finshin_sdk 与同目录一级相对导入
- 登记表禁相对导入，顶层只放版本与库名声明
"""

import ast
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from source_tree import iter_source_dirs

_ROOT = Path(__file__).resolve().parent.parent.parent
_ALLOWED_ROOTS = frozenset(sys.stdlib_module_names) | {"__future__", "finshin_sdk"}
_REGISTRY_NAMES = frozenset({"VERSIONS", "DATABASE"})

# 接口包同名目录是公开契约包，不是迁移登记表
_SDK_MIGRATION_ROOT = (_ROOT / "finshin" / "sdk" / "src" / "migration").resolve()


def _roots() -> tuple[Path, ...]:
    """在场的迁移根，缺目录不报错"""
    return tuple(
        sorted(
            path
            for path in iter_source_dirs(_ROOT)
            if path.resolve() != _SDK_MIGRATION_ROOT
        )
    )


def _tree(path: Path) -> ast.Module:
    return ast.parse(path.read_text(encoding="utf-8"), filename=str(path))


def _imports(tree: ast.Module) -> list[tuple[int, str, int]]:
    """(相对层级, 绝对名, 行号)"""
    found: list[tuple[int, str, int]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            found.append((node.level, node.module or "", node.lineno))
        elif isinstance(node, ast.Import):
            found.extend((0, alias.name, node.lineno) for alias in node.names)
    return found


def _versions(registration: ast.Module) -> tuple[str, ...]:
    for node in registration.body:
        target = node.target if isinstance(node, ast.AnnAssign) else node
        if isinstance(node, ast.Assign):
            target = next(
                (item for item in node.targets if isinstance(item, ast.Name)), None
            )
        if isinstance(target, ast.Name) and target.id == "VERSIONS":
            return tuple(ast.literal_eval(node.value))
    return ()


class TestMigrationImports(unittest.TestCase):
    """迁移根的导入白名单"""

    def test_host_migration_root_is_found(self) -> None:
        """宿主自己的迁移根必须在扫描结果里"""
        host = (_ROOT / "src" / "migration").resolve()
        self.assertIn(host, [path.resolve() for path in _roots()])

    def test_registration_has_no_relative_import(self) -> None:
        """登记表只许绝对导入，且只许标准库与接口包"""
        for root in _roots():
            path = root / "__init__.py"
            self.assertTrue(path.is_file(), path)
            for level, module, line in _imports(_tree(path)):
                self.assertEqual(level, 0, f"{path}:{line} 登记表用了相对导入")
                if module:
                    with self.subTest(path=path, line=line):
                        self.assertIn(module.partition(".")[0], _ALLOWED_ROOTS)

    def test_registration_declares_registry_only(self) -> None:
        """登记表顶层只放 VERSIONS 与插件的 DATABASE"""
        for root in _roots():
            tree = _tree(root / "__init__.py")
            names = set()
            for node in tree.body:
                if isinstance(node, ast.Assign):
                    names.update(
                        target.id
                        for target in node.targets
                        if isinstance(target, ast.Name)
                    )
                elif isinstance(node, ast.AnnAssign) and isinstance(
                    node.target, ast.Name
                ):
                    names.add(node.target.id)
            with self.subTest(root=root):
                self.assertLessEqual(names, _REGISTRY_NAMES)

    def test_version_sources_import_inside_whitelist(self) -> None:
        """版本脚本的绝对导入只许标准库与接口包，相对导入只放一级"""
        checked = 0
        for root in _roots():
            for path in sorted(root.rglob("*.py")):
                if path == root / "__init__.py":
                    continue
                checked += 1
                for level, module, line in _imports(_tree(path)):
                    with self.subTest(path=path, line=line):
                        if level:
                            self.assertEqual(level, 1)
                        else:
                            self.assertIn(module.partition(".")[0], _ALLOWED_ROOTS)
        self.assertGreater(checked, 0, "迁移根下一份版本脚本都没扫到")

    def test_registered_versions_have_entry_files(self) -> None:
        """每个登记版本都有版本门面"""
        for root in _roots():
            registration = _tree(root / "__init__.py")
            for version in _versions(registration):
                with self.subTest(root=root, version=version):
                    self.assertTrue((root / version / "__init__.py").is_file())


if __name__ == "__main__":
    unittest.main()
