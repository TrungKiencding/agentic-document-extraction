from typing import Any

import orjson


def dumps(data: Any) -> str:
    """Serialize nhanh va on dinh cho payload JSON lon."""

    return orjson.dumps(data, option=orjson.OPT_INDENT_2).decode("utf-8")
