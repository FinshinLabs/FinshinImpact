"""平台凭证声明读取的单元测试

- 假声明换标签、提示与身份推导，读取口原样取出
- 清单缺席、入口导不进、入口没交声明或越界，一律交 None
"""

import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))

from exceptions import AdapterImportError
from finshin_sdk.contracts import CredentialField, CredentialSpec
from finshin_sdk.domain.ids import PlatformCode
from finshin_sdk.dto import AdapterManifestDTO
from services import adapter_credential as credential_mod

_SPEC = CredentialSpec(
    section="credential",
    fields=(
        CredentialField(
            key="token",
            label="假凭证",
            desc="这行是输入框下的提示",
            invalid="这行是认不出时的提示",
        ),
    ),
    instance_code=lambda values, _platform: (
        f"fake.{values['token']}" if values.get("token") else ""
    ),
)

_CARD = AdapterManifestDTO(
    platform=PlatformCode("tg"), deps=(), sdk_requires="", entry="fake_entry"
)


class TestAdapterCredential(unittest.TestCase):
    """按平台码取凭证声明"""

    def _take(self, entry_module: object) -> CredentialSpec | None:
        """装着假入口件取一次声明"""
        with (
            patch.object(
                credential_mod,
                "load_adapter_manifests",
                lambda: {PlatformCode("tg"): _CARD},
            ),
            patch.object(credential_mod, "import_module", lambda _name: entry_module),
        ):
            return credential_mod.credential_of(PlatformCode("tg"))

    def test_declaration_comes_out_whole(self) -> None:
        """假声明的段名、格子、提示与身份推导原样取出"""
        entry = SimpleNamespace(parts=lambda: SimpleNamespace(credential=_SPEC))
        spec = self._take(entry)
        self.assertIs(spec, _SPEC)
        self.assertEqual(spec.section, "credential")
        self.assertEqual(spec.fields[0].key, "token")
        self.assertEqual(spec.fields[0].label, "假凭证")
        self.assertEqual(spec.fields[0].desc, "这行是输入框下的提示")
        self.assertEqual(spec.fields[0].invalid, "这行是认不出时的提示")
        self.assertEqual(
            spec.instance_code({"token": "abc"}, PlatformCode("tg")), "fake.abc"
        )
        self.assertEqual(spec.instance_code({"token": ""}, PlatformCode("tg")), "")

    def test_unlisted_platform_gives_none(self) -> None:
        """清单里没有这一平台即交 None"""
        with patch.object(credential_mod, "load_adapter_manifests", lambda: {}):
            self.assertIsNone(credential_mod.credential_of(PlatformCode("qq")))

    def test_entry_without_parts_gives_none(self) -> None:
        """入口模块没交 parts 即交 None"""
        self.assertIsNone(self._take(SimpleNamespace()))

    def test_entry_import_failure_gives_none(self) -> None:
        """入口模块导不进即交 None"""

        def _boom(_name: str) -> object:
            raise ImportError("fake 包不在环境里")

        with (
            patch.object(
                credential_mod,
                "load_adapter_manifests",
                lambda: {PlatformCode("tg"): _CARD},
            ),
            patch.object(credential_mod, "import_module", _boom),
        ):
            self.assertIsNone(credential_mod.credential_of(PlatformCode("tg")))

    def test_disallowed_import_gives_none_without_importing_entry(self) -> None:
        """外部件引了本体内部或界面库时交 None 且不导入入口"""
        card = AdapterManifestDTO(
            platform=PlatformCode("tg"),
            deps=(),
            sdk_requires="",
            entry="fake_adapter.entry",
        )
        with (
            patch.object(
                credential_mod,
                "load_adapter_manifests",
                lambda: {PlatformCode("tg"): card},
            ),
            patch.object(
                credential_mod,
                "check_entry_scope",
                side_effect=AdapterImportError("tg", "system", "fake_entry.py"),
            ) as check_entry_scope,
            patch.object(credential_mod, "import_module") as import_module,
        ):
            self.assertIsNone(credential_mod.credential_of(PlatformCode("tg")))

        check_entry_scope.assert_called_once_with(
            PlatformCode("tg"), "fake_adapter.entry"
        )
        import_module.assert_not_called()


if __name__ == "__main__":
    unittest.main()
