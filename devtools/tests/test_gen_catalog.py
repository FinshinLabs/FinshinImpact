"""在线目录生成器的单元测试

- 归属判定只看默认分支声明里的分发名，仓名不参与
- 最新一版的平台码、版本与直链取自该版声明与 release 附件自报的值
- 旧版本的版本号取 wheel 文件名，缺件的只丢那一版
- 适配器各版带自己声明的接口包区间，读不出即少这一个键
- 陌生仓与没发版的仓跳过，发过版却缺件的当场报错
- 内置件跳过，不占接口包段位
- 生成的目录由本体直接读回，插件逐版保留各自的接口包区间
"""

import base64
import os
import sys
import unittest
from pathlib import Path
from typing import Any
from unittest.mock import patch

from finshin_sdk import PROJECT_MANIFEST_FILE

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "packaging"))

import gen_catalog
import gen_release

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))

from system.profile_env import set_profile

set_profile("tg.000000")

from services import catalog as catalog_mod

_SDK_REPO = "FinshinLabs/FinshinSDK"
_TG_REPO = "FinshinLabs/FinshinAdapterTG"
_OTHER_REPO = "FinshinLabs/hello-world"
_XX_REPO = "FinshinLabs/FinshinAdapterXX"
_PLUGIN_REPO = "FinshinLabs/FinshinPluginDemo"
_BUNDLED_REPO = "FinshinLabs/FinshinBundledHelp"
_SHA = "1" * 64
_SDK_REQUIRES = ">=0.1.0,<0.2.0"
_SDK_PIN = f"finshin-sdk{_SDK_REQUIRES}"
_SDK_URL = f"https://example.invalid/{_SDK_REPO}/releases/download/9.9.9/finshin_sdk-9.9.9-py3-none-any.whl"
_TG_URL = f"https://example.invalid/{_TG_REPO}/releases/download/9.9.9/finshin_adapter_tg-9.9.9-py3-none-any.whl"
_PLUGIN_URL = f"https://example.invalid/{_PLUGIN_REPO}/releases/download/9.9.9/finshin_plugin_demo-9.9.9-py3-none-any.whl"


def _decl(
    distribution: str,
    dependencies: tuple[str, ...] = (),
) -> dict[str, Any]:
    """把一份声明编成 contents 接口回的结构"""
    lines = [
        "[project]",
        f'name = "{distribution}"',
        'version = "9.9.9"',
    ]
    if dependencies:
        pins = ", ".join(f'"{pin}"' for pin in dependencies)
        lines.append(f"dependencies = [{pins}]")
    if distribution.startswith("finshin-adapter-"):
        # 旧表故意写错值：平台码只认 project.name，读侧不得再认这张表
        lines += ["", "[tool.finshin-adapter]", 'platform = "ignored"']
    blob = base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii")

    return {"content": blob}


def _decl_at(repo: str, ref: str) -> str:
    """某仓某个 tag 检出点声明的假响应键"""
    return f"{repo}/contents/{PROJECT_MANIFEST_FILE}?ref={ref}"


def _asset(distribution: str, version: str, url: str, digest: str) -> dict[str, Any]:
    """拼一份 wheel 附件"""
    stem = distribution.replace("-", "_")

    return {
        "name": f"{stem}-{version}-py3-none-any.whl",
        "browser_download_url": url,
        "digest": digest,
    }


def _release(
    distribution: str, url: str, digest: str = f"sha256:{_SHA}"
) -> dict[str, Any]:
    """把一份最新 release 的附件表回结构"""
    return {
        "tag_name": "9.9.9",
        "assets": [_asset(distribution, "9.9.9", url, digest)],
    }


def _older(
    distribution: str, version: str, digest: str = f"sha256:{_SHA}"
) -> dict[str, Any]:
    """一版旧 release，tag 与 wheel 文件名用同一版本串"""
    stem = distribution.replace("-", "_")
    name = f"{stem}-{version}-py3-none-any.whl"

    return {
        "tag_name": version,
        "assets": [
            _asset(
                distribution,
                version,
                f"https://example.invalid/releases/download/{version}/{name}",
                digest,
            )
        ],
    }


def _repo(full_name: str) -> dict[str, Any]:
    """拼一行仓清单"""
    return {"full_name": full_name, "default_branch": "main", "archived": False}


class CatalogStub:
    """按 URL 分发假响应的取件替身

    - 表里最长的命中键生效，带 ref 的键据此把默认分支与各 tag 分开
    """

    def __init__(self, repos: list[dict[str, Any]], table: dict[str, Any]) -> None:
        """装入仓清单与按 URL 取用的假响应"""
        self.repos = repos
        self.table = table
        self.asked: list[str] = []

    def __call__(self, url: str) -> Any:
        self.asked.append(url)
        hits = [needle for needle in self.table if needle in url]
        if hits:
            return self.table[max(hits, key=len)]
        if "users/FinshinLabs/repos" in url:
            return self.repos
        return None


class TestGenCatalog(unittest.TestCase):
    """生成器聚合、版本清单与报错"""

    def setUp(self) -> None:
        """把账号名固定成测试用值"""
        self._owner = os.environ.get("GITHUB_REPOSITORY")
        os.environ["GITHUB_REPOSITORY"] = "FinshinLabs/FinshinImpact"
        self.addCleanup(self._restore)

    def _restore(self) -> None:
        """还原账号环境变量"""
        if self._owner is None:
            os.environ.pop("GITHUB_REPOSITORY", None)
        else:
            os.environ["GITHUB_REPOSITORY"] = self._owner

    def _build_all(self, table: dict[str, Any], repos: list[dict[str, Any]]) -> str:
        """用假响应生成一份目录文本"""
        with patch.object(gen_release, "_get", CatalogStub(repos, table)):
            return gen_catalog._build_all()

    def _plugin_table(self, listed: Any = None) -> dict[str, Any]:
        """插件仓的声明与 release 假响应"""
        newest = _release("finshin-plugin-demo", _PLUGIN_URL)

        return {
            f"{_PLUGIN_REPO}/contents": _decl("finshin-plugin-demo", (_SDK_PIN,)),
            f"{_PLUGIN_REPO}/releases/latest": newest,
            f"{_PLUGIN_REPO}/releases?": (listed if listed is not None else [newest]),
        }

    def _both(self, tg_list: Any = None) -> dict[str, Any]:
        """接口包与 tg 各一份假响应表，tg 的 release 列表可另给"""
        tg_release = _release("finshin-adapter-tg", _TG_URL)

        return {
            f"{_SDK_REPO}/contents": _decl("finshin-sdk"),
            f"{_TG_REPO}/contents": _decl("finshin-adapter-tg", (_SDK_PIN,)),
            f"{_SDK_REPO}/releases/latest": _release("finshin-sdk", _SDK_URL),
            f"{_SDK_REPO}/releases?": [_release("finshin-sdk", _SDK_URL)],
            f"{_TG_REPO}/releases/latest": tg_release,
            f"{_TG_REPO}/releases?": tg_list if tg_list is not None else [tg_release],
        }

    def _two(self) -> list[dict[str, Any]]:
        """生成目录用的两只仓"""
        return [_repo(_SDK_REPO), _repo(_TG_REPO)]

    def test_two_releases_agree_with_reader(self) -> None:
        """接口包与适配器各成一段，段名键位与本体读侧同值"""
        text = self._build_all(self._both(), self._two())

        self.assertIn("[sdk]", text)
        self.assertIn("[[adapter]]", text)
        self.assertIn(f'url = "{_TG_URL}"', text)
        self.assertIn(f'sha256 = "{_SHA}"', text)
        self.assertIn('platform = "tg"', text)
        self.assertIn('version = "9.9.9"', text)

    def test_latest_row_carries_sdk_requires(self) -> None:
        """最新一版的行与版本条目都带接口包区间，接口包段不写"""
        text = self._build_all(self._both(), self._two())

        sdk_part, _, adapter_part = text.partition("[[adapter]]")
        self.assertNotIn("sdk_requires", sdk_part)
        self.assertIn(f'sdk_requires = "{_SDK_REQUIRES}"', adapter_part)
        self.assertEqual(text.count(f'sdk_requires = "{_SDK_REQUIRES}"'), 2)

    def test_older_rows_carry_their_own_sdk_requires(self) -> None:
        """旧版逐版回读各自 tag 的声明，各写各的区间"""
        listed = [
            _release("finshin-adapter-tg", _TG_URL),
            _older("finshin-adapter-tg", "8.8.8"),
            _older("finshin-adapter-tg", "7.7.7"),
        ]
        table = self._both(listed)
        table[_decl_at(_TG_REPO, "8.8.8")] = _decl(
            "finshin-adapter-tg", ("finshin-sdk>=0.0.9,<0.1.0",)
        )
        table[_decl_at(_TG_REPO, "7.7.7")] = _decl(
            "finshin-adapter-tg", ("finshin-sdk>=0.0.5,<0.0.9",)
        )
        text = self._build_all(table, self._two())

        self.assertEqual(text.count('sdk_requires = ">=0.0.9,<0.1.0"'), 1)
        self.assertEqual(text.count('sdk_requires = ">=0.0.5,<0.0.9"'), 1)

    def test_older_version_comes_from_wheel_name(self) -> None:
        """旧版版本号取 wheel 文件名，tag 名不参与"""
        older = _older("finshin-adapter-tg", "8.8.8")
        older["tag_name"] = "8.8.7"
        table = self._both([_release("finshin-adapter-tg", _TG_URL), older])
        text = self._build_all(table, self._two())

        self.assertIn('version = "8.8.8"', text)
        self.assertNotIn('version = "8.8.7"', text)

    def test_older_tag_without_declaration_keeps_version(self) -> None:
        """老 tag 的声明读不出即少一个键，这一版照进目录也不报错"""
        listed = [
            _release("finshin-adapter-tg", _TG_URL),
            _older("finshin-adapter-tg", "0.1.0"),
        ]
        table = self._both(listed)
        table[_decl_at(_TG_REPO, "0.1.0")] = None
        text = self._build_all(table, self._two())

        self.assertEqual(text.count("[[adapter.versions]]"), 2)
        self.assertIn('version = "0.1.0"', text)
        self.assertEqual(text.count(f'sdk_requires = "{_SDK_REQUIRES}"'), 2)

    def test_version_list_keeps_latest_first(self) -> None:
        """一只发行件的行内带版本清单，最新那一版在最前"""
        listed = [
            _release("finshin-adapter-tg", _TG_URL),
            _older("finshin-adapter-tg", "8.8.8"),
        ]
        text = self._build_all(self._both(listed), self._two())

        self.assertEqual(text.count("[[adapter.versions]]"), 2)
        self.assertLess(text.index("9.9.9"), text.index("8.8.8"))

    def test_older_digest_absent_is_dropped(self) -> None:
        """旧版没报指纹即只丢那一版，最新那一版照进目录"""
        listed = [
            _release("finshin-adapter-tg", _TG_URL),
            _older("finshin-adapter-tg", "8.8.8", digest=""),
        ]
        text = self._build_all(self._both(listed), self._two())

        self.assertEqual(text.count("[[adapter.versions]]"), 1)
        self.assertNotIn("8.8.8", text)

    def test_latest_without_digest_raises(self) -> None:
        """最新那一版没报指纹即报错，不出半截目录"""
        table = self._both()
        table[f"{_TG_REPO}/releases/latest"] = _release(
            "finshin-adapter-tg", _TG_URL, digest=""
        )
        with self.assertRaises(RuntimeError):
            self._build_all(table, self._two())

    def test_version_list_not_capped(self) -> None:
        """一只发行件的版本清单不截断，多发的尽数进目录"""
        listed = [
            _release("finshin-adapter-tg", _TG_URL),
            *(_older("finshin-adapter-tg", f"0.{n}.0") for n in range(1, 15)),
        ]
        text = self._build_all(self._both(listed), self._two())

        self.assertEqual(text.count("[[adapter.versions]]"), 15)
        self.assertIn('version = "0.14.0"', text)

    def test_release_list_reads_next_page(self) -> None:
        """首页取满一页即翻页接着取，第二页的版本也进清单"""
        first = [
            _release("finshin-sdk", _SDK_URL),
            *(_older("finshin-sdk", f"8.{n}.0") for n in range(1, 100)),
        ]
        table = self._both()
        table[f"{_SDK_REPO}/releases?per_page=100&page=1"] = first
        table[f"{_SDK_REPO}/releases?per_page=100&page=2"] = [
            _older("finshin-sdk", "7.0.0")
        ]
        text = self._build_all(table, self._two())

        self.assertEqual(text.count("[[sdk.versions]]"), 101)
        self.assertIn('version = "7.0.0"', text)

    def test_release_page_failure_fails_build(self) -> None:
        """翻页取不到即整次生成失败，不出一份悄悄截断的目录"""
        first = [
            _release("finshin-sdk", _SDK_URL),
            *(_older("finshin-sdk", f"8.{n}.0") for n in range(1, 100)),
        ]
        table = self._both()
        table[f"{_SDK_REPO}/releases?per_page=100&page=1"] = first
        table[f"{_SDK_REPO}/releases?per_page=100&page=2"] = None

        with self.assertRaises(RuntimeError):
            self._build_all(table, self._two())

    def test_draft_and_prerelease_not_listed(self) -> None:
        """草稿与预发布的 release 不进版本清单"""
        listed = [
            _release("finshin-adapter-tg", _TG_URL),
            dict(_older("finshin-adapter-tg", "8.8.8"), draft=True),
            dict(_older("finshin-adapter-tg", "7.7.7"), prerelease=True),
        ]
        text = self._build_all(self._both(listed), self._two())

        self.assertEqual(text.count("[[adapter.versions]]"), 1)
        self.assertNotIn("8.8.8", text)
        self.assertNotIn("7.7.7", text)

    def test_repeated_version_listed_once(self) -> None:
        """两个 tag 撞出同一个版本号时清单只留一条"""
        listed = [
            _release("finshin-adapter-tg", _TG_URL),
            _older("finshin-adapter-tg", "9.9.9"),
        ]
        text = self._build_all(self._both(listed), self._two())

        self.assertEqual(text.count("[[adapter.versions]]"), 1)

    def test_stranger_repo_skipped(self) -> None:
        """分发名不属这一族的仓不进目录也不报错"""
        table = self._both()
        table[f"{_OTHER_REPO}/contents"] = None
        text = self._build_all(
            table, [_repo(_SDK_REPO), _repo(_TG_REPO), _repo(_OTHER_REPO)]
        )

        self.assertNotIn("hello-world", text)
        self.assertEqual(text.count("[[adapter]]"), 1)

    def test_family_without_release_skipped(self) -> None:
        """属这一族却还没发版的仓跳过，另一只照常进目录"""
        xx_url = "https://example.invalid/finshin_adapter_xx-9.9.9-py3-none-any.whl"
        xx = _release("finshin-adapter-xx", xx_url)
        table = self._both()
        table[f"{_XX_REPO}/contents"] = _decl("finshin-adapter-xx")
        table[f"{_TG_REPO}/releases/latest"] = None
        table[f"{_TG_REPO}/releases?"] = []
        table[f"{_XX_REPO}/releases/latest"] = xx
        table[f"{_XX_REPO}/releases?"] = [xx]
        text = self._build_all(
            table, [_repo(_SDK_REPO), _repo(_TG_REPO), _repo(_XX_REPO)]
        )

        self.assertIn("[sdk]", text)
        self.assertEqual(text.count("[[adapter]]"), 1)
        self.assertIn('platform = "xx"', text)
        self.assertNotIn("tg", text)

    def test_no_adapter_at_all_raises(self) -> None:
        """一只适配器都没取到即报错，发布物没平台可用"""
        table = {
            f"{_SDK_REPO}/contents": _decl("finshin-sdk"),
            f"{_SDK_REPO}/releases/latest": _release("finshin-sdk", _SDK_URL),
            f"{_SDK_REPO}/releases?": [_release("finshin-sdk", _SDK_URL)],
        }
        with self.assertRaises(RuntimeError):
            self._build_all(table, [_repo(_SDK_REPO)])

    def test_missing_wheel_raises(self) -> None:
        """发过版却取不到 wheel 即报错，不出半截目录"""
        table = self._both()
        table[f"{_TG_REPO}/releases/latest"] = {"tag_name": "9.9.9", "assets": []}
        with self.assertRaises(RuntimeError) as caught:
            self._build_all(table, self._two())

        self.assertIn(_TG_REPO, str(caught.exception))

    def test_plugin_section_matches_shape(self) -> None:
        """插件目录与适配器目录同形，段名与行键各自固定"""
        table = self._both()
        table.update(self._plugin_table())
        repos = [*self._two(), _repo(_PLUGIN_REPO)]
        text = self._build_all(table, repos)

        self.assertIn("[sdk]", text)
        self.assertIn("[[plugin]]", text)
        self.assertIn('plugin = "demo"', text)
        self.assertIn(f'url = "{_PLUGIN_URL}"', text)
        self.assertIn(f'sdk_requires = "{_SDK_REQUIRES}"', text)
        self.assertIn("[[plugin.versions]]", text)
        self.assertLess(text.index("[[adapter]]"), text.index("[[plugin]]"))
        self.assertEqual(text.count("[sdk]"), 1)

    def test_plugin_older_rows_carry_their_own_sdk_requires(self) -> None:
        """插件旧版逐版回读各自 tag 的声明"""
        listed = [_release("finshin-plugin-demo", _PLUGIN_URL)]
        listed.append(_older("finshin-plugin-demo", "8.8.8"))
        table = self._both()
        table.update(self._plugin_table(listed))
        table[_decl_at(_PLUGIN_REPO, "8.8.8")] = _decl(
            "finshin-plugin-demo", ("finshin-sdk>=0.0.9,<0.1.0",)
        )
        text = self._build_all(table, [*self._two(), _repo(_PLUGIN_REPO)])

        self.assertEqual(text.count("[[plugin.versions]]"), 2)
        catalog = catalog_mod._parse(text)
        self.assertEqual(catalog.rejects, ())
        self.assertIsNotNone(catalog.sdk)
        self.assertIn("tg", catalog.adapters)
        row = catalog.plugins["demo"]
        self.assertEqual(row.url, _PLUGIN_URL)
        self.assertEqual(row.sdk_requires, _SDK_REQUIRES)
        newest, older = row.versions
        self.assertEqual(
            (newest.version, newest.sdk_requires), ("9.9.9", _SDK_REQUIRES)
        )
        self.assertEqual(older.distribution, "finshin-plugin-demo")
        self.assertEqual(
            (older.version, older.sdk_requires), ("8.8.8", ">=0.0.9,<0.1.0")
        )
        self.assertEqual(older.sha256, _SHA)
        self.assertIn("/8.8.8/", older.url)

    def test_plugin_catalog_without_plugin_still_has_sdk(self) -> None:
        """一只插件都没发版时仍写出接口包段，不拖垮适配器目录"""
        text = self._build_all(self._both(), self._two())

        self.assertIn("[sdk]", text)
        self.assertNotIn("[[plugin]]", text)

    def test_bundled_repo_not_listed(self) -> None:
        """内置件不进在线目录，接口包段仍是那一只"""
        table = self._both()
        table[f"{_BUNDLED_REPO}/contents"] = _decl("finshin-bundled-help", (_SDK_PIN,))
        text = self._build_all(
            table, [_repo(_SDK_REPO), _repo(_TG_REPO), _repo(_BUNDLED_REPO)]
        )

        self.assertEqual(text.count("[sdk]"), 1)
        self.assertIn(f'url = "{_SDK_URL}"', text)
        self.assertNotIn("finshin-bundled", text)

    def test_bundled_repo_does_not_take_sdk_slot(self) -> None:
        """账号下只有内置件时不能顶替接口包段，缺接口包照报错"""
        table = {
            f"{_BUNDLED_REPO}/contents": _decl("finshin-bundled-help", (_SDK_PIN,)),
            f"{_TG_REPO}/contents": _decl("finshin-adapter-tg", (_SDK_PIN,)),
            f"{_TG_REPO}/releases/latest": _release("finshin-adapter-tg", _TG_URL),
            f"{_TG_REPO}/releases?": [_release("finshin-adapter-tg", _TG_URL)],
        }
        with self.assertRaises(RuntimeError):
            self._build_all(table, [_repo(_TG_REPO), _repo(_BUNDLED_REPO)])

    def test_plugin_without_digest_raises(self) -> None:
        """插件最新那一版没报指纹即报错，不出半截目录"""
        table = self._both()
        table.update(self._plugin_table())
        table[f"{_PLUGIN_REPO}/releases/latest"] = _release(
            "finshin-plugin-demo", _PLUGIN_URL, digest=""
        )

        with self.assertRaises(RuntimeError):
            self._build_all(table, [*self._two(), _repo(_PLUGIN_REPO)])

    def test_no_sdk_raises(self) -> None:
        """取不到接口包即报错，缺它本体起不来"""
        table = {
            f"{_TG_REPO}/contents": _decl("finshin-adapter-tg"),
            f"{_TG_REPO}/releases/latest": _release("finshin-adapter-tg", _TG_URL),
            f"{_TG_REPO}/releases?": [_release("finshin-adapter-tg", _TG_URL)],
        }
        with self.assertRaises(RuntimeError):
            self._build_all(table, [_repo(_TG_REPO)])


if __name__ == "__main__":
    unittest.main()
