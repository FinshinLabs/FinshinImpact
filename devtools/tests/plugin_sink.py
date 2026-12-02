"""用例侧插件路由挂载替身"""


class FakeSink:
    """只记下挂上来的路由的挂载口"""

    def __init__(self) -> None:
        self.routers: list[object] = []

    def include_router(self, router: object) -> None:
        self.routers.append(router)
