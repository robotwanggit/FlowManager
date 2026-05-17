from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable

from api.errors import ApiError

Handler = Callable[..., Any]


@dataclass(slots=True)
class Route:
    method: str
    path: str
    handler: Handler


@dataclass(slots=True)
class App:
    routes: list[Route] = field(default_factory=list)

    def add_route(self, method: str, path: str, handler: Handler) -> None:
        self.routes.append(Route(method=method.upper(), path=path, handler=handler))

    def route_table(self) -> list[dict[str, str]]:
        return [{"method": route.method, "path": route.path} for route in self.routes]

    def handle_error(self, exc: Exception) -> dict[str, Any]:
        if isinstance(exc, ApiError):
            return exc.to_response()
        return {
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "Unexpected server error",
                "details": {},
            }
        }


def create_app() -> App:
    app = App()

    try:
        from api.flow_definitions import register_routes as register_flow_definition_routes

        register_flow_definition_routes(app)
    except ImportError:
        pass

    try:
        from api.flow_runs import register_routes as register_flow_run_routes

        register_flow_run_routes(app)
    except ImportError:
        pass

    return app
