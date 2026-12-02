from contextvars import ContextVar

serpapi_key_var: ContextVar[str | None] = ContextVar("serpapi_key", default=None)
budget_cap_var: ContextVar[float | None] = ContextVar("budget_cap", default=None)