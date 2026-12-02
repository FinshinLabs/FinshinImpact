"""配置装配与点分段名的回归用例

- ConfigIO：点分三层段名读写，notes 子表读盘丢弃
- _ConfigManager：按来源身份与段名拼出的段名取到值
- ensure_config：缺文件时逐来源复制默认值，已有文件不读不写
- assemble：同一身份码被两份认领时拒后交的那份并点名，同一来源段内重键只留先出现的
  那一项，跨来源同名段各留各的
- config_sources：各来源自己交标题与段，装载不成的插件那一只不进配置
- 无 ai 时插件登记与读配置跑通
- 文件型字段不进默认配置、说明与探测取值
"""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))

from system.profile_env import set_profile

set_profile("tg.000000")

from catalog_bind import bind_test_catalog
from config_plan import adapter_sections, fake_adapter_parts
from plugin_sink import FakeSink

from bot._managers import _config_sources as config_sources_module
from bundled.ai._config import CONFIG_SOURCE, AIConfig
from finshin_sdk import bind_plugin_catalog
from finshin_sdk.contracts import (
    FieldSpec,
    PluginDeclaration,
    PluginManifestDTO,
    ProbeContext,
    SectionSpec,
)
from finshin_sdk.domain.config import ConfigPath, ConfigRef
from finshin_sdk.domain.ids import SourceCode
from system.plugin_roster import BUNDLED_PLUGINS_PKG
from utils.config import (
    FieldSchema,
    SourceEntry,
    SourceKind,
    TabSchema,
    _assemble,
    current_plan,
    ensure_config,
    ensure_source_files,
    load_config,
    source_values,
)
from utils.config import _sources as _sources_module
from utils.config._io import ConfigIO
from utils.config._schema import build_schema
from utils.config_state import SourceConfigView, _ConfigManager, config_manager
from utils.plugin import _register

_PROXY_VALUE = "http://127.0.0.1:7890"

_AI = CONFIG_SOURCE.sections  # 插件自己交出的段


def _temp_file() -> Path:
    """临时目录里开一份配置文件路径"""
    return Path(tempfile.mkdtemp()) / "config.toml"


def _section_spec(name: str, *items: tuple[str, str, str]) -> SectionSpec:
    """造一段声明，每项写「键名 默认值 说明」"""
    return SectionSpec(
        section=name,
        title=name,
        fields=tuple(
            FieldSpec(
                section=name,
                key=key,
                value_type=str,
                default=value,
                label=key,
                desc=desc,
            )
            for key, value, desc in items
        ),
    )


def _source_entry(kind: SourceKind, code: str, *sections: SectionSpec) -> SourceEntry:
    """造一份来源交出，段序即声明序"""
    return SourceEntry(kind, code, code, sections)


def _table_heads(path: Path) -> list[str]:
    """盘上表头行的顺序，来源块行不算"""
    return [
        line
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.startswith("[") and not line.startswith("[[")
    ]


def _manifest(name: str, title: str) -> PluginManifestDTO:
    """造一份只交名字与标题的加载记录"""
    return PluginManifestDTO(
        name=name,
        module=f"{BUNDLED_PLUGINS_PKG}.{name}",
        deps=(),
        declaration=PluginDeclaration(title=title, summary=""),
    )


class TestDottedSectionRoundtrip(unittest.TestCase):
    """回归点

    - 段名写成三层点分串，盘上是嵌套表，读回内存与单层段名同值
    """

    def test_three_level_writes_nested_table(self) -> None:
        """三层段名落盘写的是 [adapter.tg.proxy] 而不是带引号的键"""
        path = _temp_file()
        data = {"adapter.tg.proxy": {"proxy": _PROXY_VALUE, "proxy_mode": "auto"}}

        ConfigIO(path).save(data, notes={})

        text = path.read_text(encoding="utf-8")
        self.assertIn('id = "adapter.tg"', text)
        self.assertIn("[source.proxy]", text)
        self.assertNotIn('["proxy"]', text)

    def test_three_level_roundtrip(self) -> None:
        """三层段名存读一轮后值不变"""
        path = _temp_file()
        data = {"adapter.tg.proxy": {"proxy": _PROXY_VALUE, "proxy_mode": "auto"}}

        ConfigIO(path).save(data, notes={})

        self.assertEqual(ConfigIO(path).load(), data)

    def test_manager_reads_assembled_section(self) -> None:
        """取值入口按来源身份与段名拼出的段名读值"""

        mgr = _ConfigManager()
        mgr._schema = [
            TabSchema(
                title="连接",
                section="proxy",
                source="adapter.tg",
                source_title="Telegram",
                fields=[FieldSchema("proxy", "代理", "", _PROXY_VALUE, str)],
            )
        ]
        mgr._schema_plan = current_plan()
        mgr.load({"adapter.tg.proxy": {"proxy": _PROXY_VALUE}})

        item = ConfigPath(source="adapter.tg", section="proxy", key="proxy")
        view = SourceConfigView(mgr, "adapter.tg")
        self.assertEqual(view.get(ConfigRef(item.section, item.key), str), _PROXY_VALUE)

    def test_notes_subtable_stays_out_of_memory(self) -> None:
        """notes 子表属文件说明，读盘不并进配置"""
        path = _temp_file()
        path.write_text(
            "[[source]]\n"
            'id = "adapter.tg"\n'
            "[source.proxy]\n"
            'proxy = "http://127.0.0.1:7890"\n'
            "[source.proxy.notes]\n"
            'proxy = "自动与仅配置代理两档使用该项"\n'
            "[[source]]\n"
            'id = "plugin.ai"\n'
            "[source.data]\n"
            "record_keep = 30.0\n"
            "[source.data.notes]\n"
            'record_keep = "闲置超过这个天数的对话记录一并删除"\n',
            encoding="utf-8",
        )

        data = ConfigIO(path).load()

        self.assertEqual(
            data,
            {
                "adapter.tg.proxy": {"proxy": _PROXY_VALUE},
                "plugin.ai.data": {"record_keep": 30.0},
            },
        )

    def test_notes_written_as_subtable_of_own_section(self) -> None:
        """notes 写在所属段之下，键名与值键同名"""
        path = _temp_file()
        data = {"adapter.tg.proxy": {"proxy": _PROXY_VALUE}}
        notes = {"adapter.tg.proxy": {"proxy": "说明文案"}}

        ConfigIO(path).save(data, notes=notes)

        text = path.read_text(encoding="utf-8")
        self.assertIn("[source.proxy.notes]", text)
        self.assertIn('proxy = "说明文案"', text)


class TestNotesFollowTheirSection(unittest.TestCase):
    """回归点

    - 值表里没有的段，说明不单独落盘
    - 段序与来源块序按交出声明排，说明键序不参与定序
    - 每段的说明紧随本段
    """

    def test_note_without_values_stays_off_disk(self) -> None:
        """还没落过盘的段不因说明写出一张无主说明表"""
        path = _temp_file()
        plan = _assemble(
            (
                _source_entry(
                    SourceKind.ADAPTER,
                    "tg",
                    _section_spec("proxy", ("url", "http://1.1.1.1:1080", "代理地址")),
                ),
                _source_entry(
                    SourceKind.PLUGIN,
                    "ai",
                    _section_spec("limits", ("depth", "3", "递归层数")),
                ),
            )
        )
        disk = {"adapter.tg.proxy": {"url": "http://1.1.1.1:1080"}}

        ConfigIO(path).save(disk, notes=plan.notes())

        self.assertEqual(_table_heads(path), ["[source.proxy]", "[source.proxy.notes]"])
        self.assertNotIn("limits", path.read_text(encoding="utf-8"))
        self.assertEqual(ConfigIO(path).load(), disk)

    def test_moved_field_leaves_no_orphan_note(self) -> None:
        """字段挪进新段后存别的来源，旧段说明不落盘，新段也不凭空出现"""
        path = _temp_file()
        tg = _source_entry(
            SourceKind.ADAPTER, "tg", _section_spec("proxy", ("url", "", "代理地址"))
        )
        before = _assemble(
            (
                tg,
                _source_entry(
                    SourceKind.PLUGIN,
                    "ai",
                    _section_spec("chat", ("greeting", "你好", "开场白")),
                ),
            )
        )
        ConfigIO(path).save(before.defaults(), notes=before.notes())
        after = _assemble(
            (
                tg,
                _source_entry(
                    SourceKind.PLUGIN,
                    "ai",
                    _section_spec("dialog", ("greeting", "你好", "开场白")),
                ),
            )
        )
        disk = {"adapter.tg.proxy": {"url": ""}, "plugin.ai.chat": {"greeting": "你好"}}

        ConfigIO(path).save(disk, notes=after.notes())

        text = path.read_text(encoding="utf-8")
        self.assertNotIn("开场白", text)
        self.assertNotIn("dialog", text)
        self.assertEqual(ConfigIO(path).load(), disk)

    def test_deleted_field_takes_its_note_off_disk(self) -> None:
        """声明删掉一个带说明的字段后重存，那条说明与它的值都不留在盘上"""
        path = _temp_file()
        before = _assemble(
            (
                _source_entry(
                    SourceKind.PLUGIN,
                    "ai",
                    _section_spec(
                        "data",
                        ("keep", "留着", "留着的那项"),
                        ("gone", "删掉", "删掉的那项"),
                    ),
                ),
            )
        )
        ConfigIO(path).save(before.defaults(), notes=before.notes())
        after = _assemble(
            (
                _source_entry(
                    SourceKind.PLUGIN,
                    "ai",
                    _section_spec("data", ("keep", "留着", "留着的那项")),
                ),
            )
        )

        ConfigIO(path).save(after.defaults(), notes=after.notes())

        text = path.read_text(encoding="utf-8")
        self.assertIn('keep = "留着的那项"', text)
        self.assertNotIn("删掉的那项", text)
        self.assertNotIn("gone", text)
        self.assertEqual(_table_heads(path), ["[source.data]", "[source.data.notes]"])
        self.assertEqual(ConfigIO(path).load(), after.defaults())

    def test_source_swap_follows_declaration_order(self) -> None:
        """两份来源换了交出顺序，块序与段序一起跟着换，说明仍紧贴本段"""
        path = _temp_file()
        tg = _source_entry(
            SourceKind.ADAPTER, "tg", _section_spec("proxy", ("url", "", "代理地址"))
        )
        ai = _source_entry(
            SourceKind.PLUGIN,
            "ai",
            _section_spec("api", ("key", "sk-1", "接口密钥")),
            _section_spec("chat", ("greeting", "你好", "开场白")),
        )

        first = _assemble((tg, ai))
        ConfigIO(path).save(first.defaults(), notes=first.notes())
        self.assertEqual(
            _table_heads(path),
            [
                "[source.proxy]",
                "[source.proxy.notes]",
                "[source.api]",
                "[source.api.notes]",
                "[source.chat]",
                "[source.chat.notes]",
            ],
        )

        second = _assemble((ai, tg))
        ConfigIO(path).save(second.defaults(), notes=second.notes())
        self.assertEqual(
            _table_heads(path),
            [
                "[source.api]",
                "[source.api.notes]",
                "[source.chat]",
                "[source.chat.notes]",
                "[source.proxy]",
                "[source.proxy.notes]",
            ],
        )
        self.assertEqual(ConfigIO(path).load(), second.defaults())


class TestSourceBlockShape(unittest.TestCase):
    """回归点

    - 来源块里除 id 还有别的直接键即拒那一块并点名，那几个键另立一段保留
    - 同一身份码写两块时只认前一块，后一块拒收并点名块序
    """

    def test_block_with_extra_keys_is_refused_and_named(self) -> None:
        """写歪一块不进气，值不丢"""
        path = _temp_file()
        path.write_text(
            "[[source]]\n"
            'id = "adapter.tg"\n'
            'proxy = "本该写成 [source.proxy]"\n'
            "[[source]]\n"
            'id = "plugin.ai"\n'
            "[source.api]\n"
            'key = "sk-真"\n',
            encoding="utf-8",
        )

        with self.assertLogs("Bot.Config", level="ERROR") as logs:
            data = ConfigIO(path).load()

        self.assertEqual(set(data), {"adapter.tg", "plugin.ai.api"})
        self.assertEqual(data["adapter.tg"]["proxy"], "本该写成 [source.proxy]")
        self.assertTrue(any("整块不进配置" in line for line in logs.output))

    def test_duplicate_identity_block_refused_and_named(self) -> None:
        """同一身份码写两块只认前一块，后一块整块不进并点名块序"""
        path = _temp_file()
        path.write_text(
            "[[source]]\n"
            'id = "plugin.ai"\n'
            "[source.data]\n"
            "record_keep = 12.0\n"
            "[[source]]\n"
            'id = "plugin.ai"\n'
            "[source.data]\n"
            "record_keep = 99.0\n",
            encoding="utf-8",
        )

        with self.assertLogs("Bot.Config", level="ERROR") as logs:
            data = ConfigIO(path).load()

        self.assertEqual(data["plugin.ai.data"]["record_keep"], 12.0)
        named = [line for line in logs.output if "重复" in line]
        self.assertEqual(len(named), 1, logs.output)
        self.assertIn("第 2 块", named[0])
        self.assertIn("第 1 块", named[0])


class TestSourceAssembly(unittest.TestCase):
    """回归点

    - 缺配置文件时逐来源交出各自默认值，段顺序即来源顺序
    - 面板左列按来源出行，大类标题取交出者给的那一份
    - 同一来源段内重键只留先出现的一项，跨来源同名段各留各的
    """

    def test_missing_file_gets_defaults_per_source(self) -> None:
        """缺文件时装配写出的段与说明都来自交出模板"""
        path = _temp_file()
        with patch("utils.config._CONFIG_FILE", path), fake_adapter_parts():
            ensure_config(config_sources_module.config_sources())

        data = ConfigIO(path).load()
        self.assertEqual(
            list(data),
            [
                "adapter.tg.proxy",
                "plugin.ai.api",
                "plugin.ai.chat",
                "plugin.ai.data",
            ],
        )
        self.assertEqual(
            data["plugin.ai.data"], {"record_keep": 30.0, "check_interval": 0.5}
        )
        self.assertEqual(data["adapter.tg.proxy"]["mode"], "auto")
        text = path.read_text(encoding="utf-8")
        self.assertIn("[source.chat.notes]", text)
        self.assertNotIn("persona", text)

    def test_file_field_stays_out_of_probe_values(self) -> None:
        """探测取值不夹带人设文件正文"""
        with fake_adapter_parts():
            schema = build_schema(_assemble(config_sources_module.config_sources()))
        tabs = tuple(tab for tab in schema if tab.source == "plugin.ai")
        values = source_values(
            tabs,
            {"plugin.ai.chat": {"persona": "old.md"}},
        )

        self.assertEqual(values["chat"], {})

    def test_local_plan_ignores_persona(self) -> None:
        """本地检查的复用键与覆盖范围只含记录与运维配置"""
        probe = CONFIG_SOURCE.probes[1]
        context = ProbeContext(
            data={"data": {"record_keep": 2.0, "check_interval": 3.0}},
            source=SourceCode("plugin.ai"),
            credential="",
            system_proxy=None,
        )

        self.assertEqual(probe.run(context).reuse_key, (2.0, 3.0))
        self.assertNotIn(ConfigRef("chat", "persona"), probe.covers)

    def test_left_column_takes_source_identity_and_title(self) -> None:
        """面板左列按来源出行，标题取交出者给的那一份"""
        with fake_adapter_parts("Telegram"):
            schema = build_schema(_assemble(config_sources_module.config_sources()))

        self.assertEqual(
            [(tab.source, tab.source_title) for tab in schema],
            [
                ("adapter.tg", "Telegram"),
                ("plugin.ai", "AI 设置"),
                ("plugin.ai", "AI 设置"),
                ("plugin.ai", "AI 设置"),
            ],
        )

    def test_record_settings_render_under_ai(self) -> None:
        """记录与运维挂在 AI 设置下，间隔名称与说明按新文案显示"""
        with fake_adapter_parts():
            schema = build_schema(_assemble(config_sources_module.config_sources()))

        record = next(
            tab for tab in schema if tab.source == "plugin.ai" and tab.section == "data"
        )
        self.assertEqual(record.source, "plugin.ai")
        self.assertEqual(record.source_title, "AI 设置")
        self.assertEqual(record.title, "记录与运维")
        self.assertEqual(record.fields[0].label, "记录保留（天）")
        self.assertEqual(record.fields[1].label, "过期检测间隔（小时）")
        self.assertEqual(
            record.fields[1].desc,
            "取值范围 0.1~720，每隔多久检查一次过期记录并清理",
        )

    def test_persona_renders_under_chat(self) -> None:
        """人设行挂在「对话」段，不落记录与运维"""
        with fake_adapter_parts():
            schema = build_schema(_assemble(config_sources_module.config_sources()))

        chat = next(
            tab for tab in schema if tab.source == "plugin.ai" and tab.section == "chat"
        )
        data = next(
            tab for tab in schema if tab.source == "plugin.ai" and tab.section == "data"
        )
        self.assertIn("persona", [field.key for field in chat.fields])
        self.assertNotIn("persona", [field.key for field in data.fields])

    def test_ai_reads_record_settings_from_own_source(self) -> None:
        """AI 按自己声明的数据段取保留天数与检测间隔"""
        with fake_adapter_parts():
            plan = _assemble(config_sources_module.config_sources())
        manager = _ConfigManager()
        manager._schema = build_schema(plan)
        manager.load({"plugin.ai.data": {"record_keep": 2.0, "check_interval": 3.0}})
        config = AIConfig(SourceConfigView(manager, "plugin.ai"))

        self.assertEqual(config.keep_seconds, 2 * 24 * 60 * 60)
        self.assertEqual(config.waiting_time, 3 * 60 * 60)

    def test_same_identity_rejects_the_later_source(self) -> None:
        """同一身份码被两份认领时后交的那份整份不进，并点名一句"""
        first = SourceEntry(SourceKind.PLUGIN, "ai", "先交的来源", _AI)
        later = SourceEntry(SourceKind.PLUGIN, "ai", "后交的来源", adapter_sections())
        path = _temp_file()
        with (
            patch("utils.config._CONFIG_FILE", path),
            self.assertLogs("Bot.Config", level="INFO") as logs,
        ):
            ensure_config((first, later))

        self.assertEqual(
            list(ConfigIO(path).load()),
            ["plugin.ai.api", "plugin.ai.chat", "plugin.ai.data"],
        )
        named = [line for line in logs.output if "被两份认领" in line]
        self.assertEqual(len(named), 1, logs.output)
        self.assertIn("proxy", named[0])

    def test_duplicate_key_in_one_section_is_refused_and_named(self) -> None:
        """同一来源同一段里键重复时只留先出现的一项，日志点名来源、段与键"""
        section = SectionSpec(
            section="api",
            title="接口",
            fields=(
                FieldSpec(
                    section="api",
                    key="key",
                    value_type=str,
                    default="sk-先",
                    label="API Key",
                    desc="",
                ),
                FieldSpec(
                    section="model",
                    key="key",
                    value_type=str,
                    default="sk-后",
                    label="API Key",
                    desc="",
                ),
            ),
        )
        source = SourceEntry(SourceKind.PLUGIN, "ai", "AI 设置", (section,))

        with self.assertLogs("Bot.Config", level="ERROR") as logs:
            plan = _assemble((source,))

        self.assertEqual(len(plan.entries[0].sections[0].fields), 1)
        self.assertEqual(plan.defaults()["plugin.ai.api"], {"key": "sk-先"})
        named = [line for line in logs.output if "重复" in line]
        self.assertEqual(len(named), 1, logs.output)
        for part in ("plugin.ai", "api", "key"):
            self.assertIn(part, named[0])

    def test_same_section_name_from_two_sources_both_kept(self) -> None:
        """两家来源各带同名段时两段都在、互不覆盖"""
        plugin_proxy = SectionSpec(
            section="proxy",
            title="代理",
            fields=(
                FieldSpec(
                    section="proxy",
                    key="proxy",
                    value_type=str,
                    default="http://2.2.2.2:1080",
                    label="代理",
                    desc="",
                ),
            ),
        )
        telegram = SourceEntry(SourceKind.ADAPTER, "tg", "Telegram", adapter_sections())
        plugin = SourceEntry(SourceKind.PLUGIN, "ai", "AI 设置", (plugin_proxy,))
        path = _temp_file()
        with patch("utils.config._CONFIG_FILE", path):
            ensure_config((telegram, plugin))

        data = ConfigIO(path).load()
        self.assertEqual(set(data), {"adapter.tg.proxy", "plugin.ai.proxy"})
        self.assertEqual(data["adapter.tg.proxy"]["mode"], "auto")
        self.assertEqual(data["adapter.tg.proxy"]["url"], "")
        self.assertEqual(data["plugin.ai.proxy"], {"proxy": "http://2.2.2.2:1080"})

    def test_plugin_that_fails_to_load_is_skipped(self) -> None:
        """装载不成的插件那一只不进配置，日志点名它"""
        path = _temp_file()
        with (
            patch("utils.config._CONFIG_FILE", path),
            fake_adapter_parts(),
            patch(
                "bot._managers._config_sources.bind_plugin_config",
                side_effect=RuntimeError,
            ),
            self.assertLogs("Bot.Config", level="ERROR") as logs,
        ):
            ensure_config(config_sources_module.config_sources())

        self.assertEqual(list(ConfigIO(path).load()), ["adapter.tg.proxy"])
        self.assertTrue(any("ai" in line for line in logs.output))


class TestNoAiStartup(unittest.TestCase):
    """回归点

    - 只有 help/grant、没有 ai 时，插件登记与读配置跑通
    """

    def setUp(self) -> None:
        self.manifests = [
            _manifest("help", "帮助"),
            _manifest("grant", "权限授权"),
        ]
        bind_plugin_catalog(lambda: self.manifests)
        self.addCleanup(bind_test_catalog)
        _register._LOADED.clear()
        self.addCleanup(_register._LOADED.clear)
        self.addCleanup(setattr, config_manager, "_schema", config_manager._schema)
        self.addCleanup(setattr, config_manager, "_config", config_manager._config)
        self.addCleanup(
            setattr, config_manager, "_schema_plan", config_manager._schema_plan
        )

    def test_register_and_read_config_without_ai(self) -> None:
        """登记后在场的插件不含 ai，来源清单与默认配置都不报 ConfigPathMissingError"""
        path = _temp_file()
        with (
            patch.object(_register, "_resolve_plugins", lambda: self.manifests),
            patch.object(
                config_sources_module,
                "instance_enabled_manifests",
                lambda: self.manifests,
            ),
            patch.object(
                _sources_module, "_PLAN", _sources_module._PLAN
            ),  # 同值打桩，退出时复位来源表
            patch("utils.config._CONFIG_FILE", path),
            fake_adapter_parts(),
        ):
            sink = FakeSink()
            report, *_ = _register.register_plugins(sink, lambda routes: routes)
            sources = config_sources_module.config_sources()
            ensure_config(sources)
            config_manager.load(load_config())
            ensure_source_files(sources)
            schema = build_schema(_assemble(sources))

        self.assertEqual(
            [(manifest.name, error) for manifest, error in report],
            [("help", None), ("grant", None)],
        )
        self.assertEqual(len(sink.routers), 2)
        self.assertNotIn("plugin.ai", {tab.source for tab in schema})


class TestUnknownTopLevel(unittest.TestCase):
    """回归点

    - 顶层旧形状残留只留一行错，不进内存
    """

    def test_unknown_section_logged_and_dropped(self) -> None:
        """顶层裸段读进来没有，日志点名那个键"""
        path = _temp_file()
        path.write_text('[proxy]\nproxy = "http://127.0.0.1:7890"\n', encoding="utf-8")

        with self.assertLogs("Bot.Config", level="ERROR") as logs:
            data = ConfigIO(path).load()

        self.assertEqual(data, {})
        self.assertTrue(any("proxy" in line for line in logs.output))


class TestExistingFileUntouched(unittest.TestCase):
    """回归点

    - 配置文件已存在时启动不动盘，模板多出来的键不补进文件
    """

    def test_existing_file_is_not_rewritten(self) -> None:
        """已填过的值照留，模板里的其它键不进文件"""
        path = _temp_file()
        ConfigIO(path).save({"plugin.ai.api": {"key": "sk-已填"}}, notes={})
        before = path.read_bytes()

        with patch("utils.config._CONFIG_FILE", path), fake_adapter_parts():
            ensure_config(config_sources_module.config_sources())

        self.assertEqual(path.read_bytes(), before)
        data = ConfigIO(path).load()
        self.assertEqual(data, {"plugin.ai.api": {"key": "sk-已填"}})


if __name__ == "__main__":
    unittest.main(verbosity=2)
