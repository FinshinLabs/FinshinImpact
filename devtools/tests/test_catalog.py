"""在线目录读取的单元测试

- 字段逐行验形态，坏行整条不进表并点名哪只发行件坏在哪一步
- 平台码只认目录里写的那一值，分发名与仓名都不参与判定
- 下载直链按独立整串收下，换 host 与换分发名互不影响
- 整份读不出与接口包段缺失各出一条说明，不牵动其余行
- 插件短名须与外部发行名一致，随包短名拒收，同名只留首条有效行
- 行内版本清单逐条验形态，坏条目只丢那一条
- 接口包区间是可选键，缺了即空串，不进必填校验
- 老读法只看行级五键，多嵌那段不进判定
"""

import sys
import tomllib
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))

from system.profile_env import set_profile

set_profile("tg.000000")

from finshin_sdk.domain.ids import PlatformCode
from services import catalog as catalog_mod
from skin.messages import CatalogMessage

# 夹具一律合成值，线上发新版不许把用例改红
_SDK_URL = "https://example.invalid/FinshinSDK/finshin_sdk-9.9.9-py3-none-any.whl"
_TG_URL = (
    "https://example.invalid/FinshinAdapterTG/finshin_adapter_tg-9.9.9-py3-none-any.whl"
)
_SHA_SDK = "0" * 64
_SHA_TG = "1" * 64
_TG_OLD_URL = (
    "https://example.invalid/FinshinAdapterTG/finshin_adapter_tg-8.8.8-py3-none-any.whl"
)
_SHA_OLD = "2" * 64

_ORDER = (
    "platform",
    "plugin",
    "distribution",
    "version",
    "url",
    "sha256",
    "sdk_requires",
)
_VERSION_ORDER = ("version", "url", "sha256", "sdk_requires")
_SDK_REQUIRES = ">=0.1.0,<0.2.0"

_SDK_FIELDS = {
    "distribution": "finshin-sdk",
    "version": "9.9.9",
    "url": _SDK_URL,
    "sha256": _SHA_SDK,
}
_TG_FIELDS = {
    "platform": str(PlatformCode("tg")),
    "distribution": "finshin-adapter-tg",
    "version": "9.9.9",
    "url": _TG_URL,
    "sha256": _SHA_TG,
    "sdk_requires": _SDK_REQUIRES,
}


_PLUGIN_FIELDS = {
    "plugin": "demo",
    "distribution": "finshin-plugin-demo",
    "version": "9.9.9",
    "url": "https://example.invalid/demo.whl",
    "sha256": "A" * 64,
}


def _section(name: str, **fields: str) -> str:
    """按固定键序拼一段目录文本"""
    header = f"[{name}]" if name == catalog_mod._SECTION_SDK else f"[[{name}]]"
    rows = [f'{key} = "{fields[key]}"' for key in _ORDER if key in fields]

    return "\n".join([header] + rows)


def _sdk_text(**overrides: str) -> str:
    """只含接口包一段的目录文本"""
    return _section(catalog_mod._SECTION_SDK, **dict(_SDK_FIELDS, **overrides)) + "\n"


def _adapter_text(*rows: dict[str, str]) -> str:
    """只含适配器条目的目录文本"""
    return "".join(_section(catalog_mod._SECTION_ADAPTER, **row) + "\n" for row in rows)


def _full_text() -> str:
    """接口包与一只适配器都齐的目录文本"""
    return _sdk_text() + _adapter_text(_TG_FIELDS)


def _version_block(section: str, *rows: dict[str, str]) -> str:
    """把版本清单写成父段下的缩进子段"""
    lines: list[str] = []
    for row in rows:
        lines.append("")
        lines.append(f"  [[{section}.versions]]")
        lines.extend(f'  {key} = "{row[key]}"' for key in _VERSION_ORDER if key in row)

    return "\n".join(lines) + "\n"


def _older(**overrides: str) -> dict[str, str]:
    """一条旧版条目，字段可逐样覆写成坏形态"""
    return {
        "version": "8.8.8",
        "url": _TG_OLD_URL,
        "sha256": _SHA_OLD,
        **overrides,
    }


def _listed_text(*rows: dict[str, str]) -> str:
    """接口包一段加一只带版本清单的适配器"""
    return _sdk_text() + _adapter_text(_TG_FIELDS) + _version_block("adapter", *rows)


class TestCatalogParse(unittest.IsolatedAsyncioTestCase):
    """在线目录文本解析"""

    async def _read(self, text: str) -> tuple[catalog_mod.Catalog, AsyncMock]:
        """喂文本走一遍读取，交出目录与取件替身"""
        fetch = AsyncMock(return_value=text)
        with patch.object(catalog_mod.GitClient, "get_pages", fetch):
            catalog = await catalog_mod.load_catalog()

        return catalog, fetch

    async def test_full_catalog(self) -> None:
        """字段齐的两段逐样收下且无拒收说明"""
        catalog, _ = await self._read(_full_text())
        if catalog.sdk is None or not catalog.adapters:
            self.fail(f"完整目录被拒收：{catalog.rejects}")

        self.assertEqual(catalog.rejects, ())
        self.assertEqual(catalog.sdk.distribution, "finshin-sdk")
        self.assertEqual(catalog.sdk.sha256, _SHA_SDK)
        self.assertEqual(catalog.adapters[PlatformCode("tg")].url, _TG_URL)

        self.assertEqual(catalog.plugins, {})

    def test_plugin_required_fields(self) -> None:
        """插件缺任一必填键只拒该行"""
        for key in _PLUGIN_FIELDS:
            with self.subTest(key=key):
                fields = _PLUGIN_FIELDS.copy()
                del fields[key]
                catalog = catalog_mod._parse(
                    _full_text() + _section("plugin", **fields)
                )
                self.assertEqual(catalog.plugins, {})
                self.assertEqual(len(catalog.rejects), 1)
                self.assertIn(
                    CatalogMessage.MISS_FIELD.format(field=key), catalog.rejects[0]
                )
                self.assertIsNotNone(catalog.sdk)
                self.assertIn(PlatformCode("tg"), catalog.adapters)

    def test_plugin_identity_and_shape(self) -> None:
        """非表、错族、短名不符、随包保留与坏直链都拒收"""
        cases = (
            ({"distribution": "other"}, CatalogMessage.PLUGIN_MISMATCH),
            ({"distribution": "finshin-adapter-demo"}, CatalogMessage.PLUGIN_MISMATCH),
            ({"distribution": "finshin-bundled-demo"}, CatalogMessage.PLUGIN_MISMATCH),
            ({"plugin": "other"}, CatalogMessage.PLUGIN_MISMATCH),
            (
                {"plugin": "help", "distribution": "finshin-plugin-help"},
                CatalogMessage.PLUGIN_RESERVED,
            ),
            ({"url": "http://example.invalid"}, CatalogMessage.BAD_URL),
        )
        for overrides, reason in cases:
            with self.subTest(overrides=overrides):
                fields = _PLUGIN_FIELDS | overrides
                catalog = catalog_mod._parse(_sdk_text() + _section("plugin", **fields))
                self.assertEqual(catalog.plugins, {})
                self.assertEqual(len(catalog.rejects), 1)
                self.assertIn(
                    reason.format(
                        name=fields["plugin"], distribution=fields["distribution"]
                    ),
                    catalog.rejects[0],
                )
        catalog = catalog_mod._parse("plugin = [1]\n" + _sdk_text())
        self.assertEqual(catalog.rejects, (CatalogMessage.PLUGIN_NOT_A_ROW,))

    def test_plugin_first_valid_row_and_versions(self) -> None:
        """坏行不占短名，坏版与重复版不挤掉有效版本"""
        text = (
            _sdk_text()
            + _section("plugin", **dict(_PLUGIN_FIELDS, sha256="bad"))
            + "\n"
        )
        text += _section("plugin", **_PLUGIN_FIELDS)
        text += _version_block(
            "plugin", _PLUGIN_FIELDS, _older(sha256="bad"), _older(), _older()
        )
        text += _section("plugin", **dict(_PLUGIN_FIELDS, version="1.0.0"))
        catalog = catalog_mod._parse(text)
        self.assertEqual(len(catalog.rejects), 2)
        self.assertIn(CatalogMessage.BAD_SHA, catalog.rejects[0])
        self.assertEqual(
            catalog.rejects[1], CatalogMessage.PLUGIN_DUP.format(name="demo")
        )
        row = catalog.plugins["demo"]
        self.assertEqual(row.sha256, "a" * 64)
        self.assertEqual(row.sdk_requires, "")
        self.assertEqual([item.version for item in row.versions], ["9.9.9", "8.8.8"])

    async def test_sdk_requires_read(self) -> None:
        """适配器行读到接口包区间，接口包段没写这一键即空串"""
        catalog, _ = await self._read(_full_text())
        if catalog.sdk is None or not catalog.adapters:
            self.fail(f"完整目录被拒收：{catalog.rejects}")

        self.assertEqual(
            catalog.adapters[PlatformCode("tg")].sdk_requires, _SDK_REQUIRES
        )
        self.assertEqual(catalog.sdk.sdk_requires, "")

    async def test_missing_sdk_requires_is_empty(self) -> None:
        """这一键写成空串也照收，读出空串"""
        catalog, _ = await self._read(
            _sdk_text() + _adapter_text(dict(_TG_FIELDS, sdk_requires=""))
        )
        if catalog.adapters.get(PlatformCode("tg")) is None:
            self.fail(f"空值被当成缺字段拒收：{catalog.rejects}")

        self.assertEqual(catalog.adapters[PlatformCode("tg")].sdk_requires, "")

    async def test_url_independent_of_distribution(self) -> None:
        """直链换 host 照收，不由分发名拼出"""
        swapped = "https://mirror.example.com/elsewhere/sdk-9.9.9-py3-none-any.whl"
        catalog, _ = await self._read(
            _sdk_text(url=swapped) + _adapter_text(_TG_FIELDS)
        )
        if catalog.sdk is None:
            self.fail(f"换过地址的行被拒收：{catalog.rejects}")

        self.assertEqual(catalog.sdk.url, swapped)
        self.assertEqual(catalog.sdk.distribution, "finshin-sdk")
        self.assertEqual(catalog.rejects, ())

    async def test_bad_sha_rejects_row(self) -> None:
        """指纹长度不对的行整条不进表并点名"""
        catalog, _ = await self._read(_sdk_text(sha256="abc123"))
        self.assertIsNone(catalog.sdk)
        self.assertEqual(len(catalog.rejects), 1)
        self.assertIn("finshin-sdk", catalog.rejects[0])
        self.assertIn("64", catalog.rejects[0])

    async def test_sha_uppercase_normalized(self) -> None:
        """大写指纹收下并归成小写"""
        catalog, _ = await self._read(_sdk_text(sha256=_SHA_SDK.upper()))
        if catalog.sdk is None:
            self.fail(f"大写指纹被拒收：{catalog.rejects}")

        self.assertEqual(catalog.sdk.sha256, _SHA_SDK)

    async def test_sha_not_hex_rejected(self) -> None:
        """非十六进制字符的指纹拒收"""
        catalog, _ = await self._read(_sdk_text(sha256="z" * 64))
        self.assertIsNone(catalog.sdk)
        self.assertEqual(len(catalog.rejects), 1)

    async def test_plain_http_url_rejected(self) -> None:
        """非 https 的直链拒收"""
        plain = _SDK_URL.replace("https://", "http://", 1)
        catalog, _ = await self._read(_sdk_text(url=plain))
        self.assertIsNone(catalog.sdk)
        self.assertIn("https", catalog.rejects[0])

    async def test_missing_field_rejected(self) -> None:
        """必填键空值的行拒收并点名缺哪一键"""
        catalog, _ = await self._read(_sdk_text(version=""))
        self.assertIsNone(catalog.sdk)
        self.assertIn("version", catalog.rejects[0])

    async def test_broken_text_rejects_all(self) -> None:
        """整份文本不是 TOML 时只出一条说明"""
        catalog, _ = await self._read("this is not a toml")
        self.assertIsNone(catalog.sdk)
        self.assertEqual(catalog.adapters, {})
        self.assertEqual(catalog.rejects, (CatalogMessage.BROKEN,))

    async def test_missing_sdk_section(self) -> None:
        """没有接口包那一段时报一句，适配器行照收"""
        catalog, _ = await self._read(_adapter_text(_TG_FIELDS))
        self.assertIsNone(catalog.sdk)
        self.assertEqual(len(catalog.adapters), 1)
        self.assertEqual(catalog.rejects, (CatalogMessage.SDK_MISSING,))


class TestPlatformJudge(unittest.IsolatedAsyncioTestCase):
    """平台码判定"""

    async def _read(self, *rows: dict[str, str]) -> catalog_mod.Catalog:
        """接口包段照旧在场，只覆写适配器条目"""
        text = _sdk_text() + _adapter_text(*rows)
        fetch = AsyncMock(return_value=text)
        with patch.object(catalog_mod.GitClient, "get_pages", fetch):
            return await catalog_mod.load_catalog()

    async def test_unknown_platform_accepted(self) -> None:
        """平台码由适配器自报，词表外的新码照常进表"""
        catalog = await self._read(dict(_TG_FIELDS, platform="wx"))
        self.assertEqual(list(catalog.adapters), [PlatformCode("wx")])
        self.assertEqual(catalog.rejects, ())

    async def test_distribution_name_not_a_judge(self) -> None:
        """分发名换掉不影响平台码认下来的那只"""
        catalog = await self._read(
            dict(_TG_FIELDS, distribution="finshin-adapter-telegram")
        )
        self.assertEqual(list(catalog.adapters), [PlatformCode("tg")])
        self.assertEqual(catalog.rejects, ())

    async def test_duplicated_platform_keeps_first(self) -> None:
        """同一平台码出现两行时只认先读到的那条"""
        later = dict(_TG_FIELDS, version="8.8.8", sha256=_SHA_SDK)
        catalog = await self._read(_TG_FIELDS, later)
        if catalog.adapters.get(PlatformCode("tg")) is None:
            self.fail(f"先读到的那行没进表：{catalog.rejects}")

        self.assertEqual(catalog.adapters[PlatformCode("tg")].version, "9.9.9")
        self.assertEqual(len(catalog.rejects), 1)
        self.assertIn(str(PlatformCode("tg")), catalog.rejects[0])


class TestVersionList(unittest.IsolatedAsyncioTestCase):
    """行内版本清单"""

    async def _read(self, text: str) -> catalog_mod.Catalog:
        """喂文本走一遍读取"""
        with patch.object(
            catalog_mod.GitClient, "get_pages", AsyncMock(return_value=text)
        ):
            return await catalog_mod.load_catalog()

    async def test_old_shape_lists_latest_only(self) -> None:
        """目录没带清单时，清单里只有行内那一版"""
        row = (await self._read(_full_text())).adapters[PlatformCode("tg")]
        self.assertEqual([item.version for item in row.versions], ["9.9.9"])

    async def test_older_versions_are_read(self) -> None:
        """清单里的旧版接行内的发行件名，各自的直链与指纹照收"""
        catalog = await self._read(_listed_text(_older()))
        if catalog.rejects:
            self.fail(f"带清单的目录被拒收：{catalog.rejects}")

        versions = catalog.adapters[PlatformCode("tg")].versions
        self.assertEqual([item.version for item in versions], ["9.9.9", "8.8.8"])
        self.assertEqual(
            {item.distribution for item in versions}, {"finshin-adapter-tg"}
        )
        self.assertEqual(versions[1].url, _TG_OLD_URL)
        self.assertEqual(versions[1].sha256, _SHA_OLD)

    async def test_older_versions_carry_sdk_requires(self) -> None:
        """旧版条目各读各的接口包区间，没写的即空串"""
        catalog = await self._read(_listed_text(_older(sdk_requires=">=0.0.9,<0.1.0")))
        versions = catalog.adapters[PlatformCode("tg")].versions
        self.assertEqual(versions[0].sdk_requires, _SDK_REQUIRES)
        self.assertEqual(versions[1].sdk_requires, ">=0.0.9,<0.1.0")

    async def test_bad_entry_dropped_row_kept(self) -> None:
        """清单里的坏条目只丢那一条，行照进表也不报拒收"""
        catalog = await self._read(
            _listed_text(_older(sha256="abc"), _older(version="7.7.7"))
        )
        if catalog.rejects:
            self.fail(f"带坏条目的目录整行被拒收：{catalog.rejects}")

        versions = catalog.adapters[PlatformCode("tg")].versions
        self.assertEqual([item.version for item in versions], ["9.9.9", "7.7.7"])

    async def test_duplicate_version_listed_once(self) -> None:
        """与行内同号的条目不进清单"""
        catalog = await self._read(_listed_text(_older(version="9.9.9")))
        versions = catalog.adapters[PlatformCode("tg")].versions
        self.assertEqual([item.version for item in versions], ["9.9.9"])

    async def test_old_reader_ignores_the_list(self) -> None:
        """行级五键单独过一遍旧判据，多嵌那段不参与"""
        text = _listed_text(_older())
        values = tomllib.loads(text)[catalog_mod._SECTION_ADAPTER][0]
        self.assertEqual(catalog_mod._row_note(values, catalog_mod._ADAPTER_KEYS), "")

        catalog = await self._read(text)
        self.assertEqual(catalog.rejects, ())
        self.assertEqual(catalog.adapters[PlatformCode("tg")].version, "9.9.9")


if __name__ == "__main__":
    unittest.main()
