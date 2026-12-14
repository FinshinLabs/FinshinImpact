"""平台凭证声明读取

- 按平台码定位适配器入口件并取凭证声明
- 清单缺席或入口没交声明一律交 None
"""

from importlib import import_module

from exceptions import AdapterImportError
from finshin_sdk.contracts import CredentialSpec
from finshin_sdk.domain.ids import PlatformCode
from system.profile_env import read_profile_data

from .adapter_manifest import check_entry_scope, load_adapter_manifests


def credential_of(platform: PlatformCode) -> CredentialSpec | None:
    """按平台码取凭证声明

    - 清单里没有这一平台、入口导不进或没交声明，一律交 None
    - 外部件引了本体内部或界面库也交 None
    """
    manifest = load_adapter_manifests().get(platform)
    if manifest is None:
        return None

    try:
        check_entry_scope(platform, manifest.entry)
        spec = import_module(manifest.entry).parts().credential
    except (AdapterImportError, ImportError, AttributeError, TypeError):
        # 第三方适配器导不进、形状不对或引了禁名时交空，窗体只出一句人话
        return None

    return spec if isinstance(spec, CredentialSpec) else None


def credential_values(code: str, spec: CredentialSpec) -> dict[str, str]:
    """按声明逐格取实例自描述文件里的现值

    - 缺键交空串，键名即凭证格子的键名
    """
    data = read_profile_data(code)
    return {field.key: str(data.get(field.key, "")).strip() for field in spec.fields}
