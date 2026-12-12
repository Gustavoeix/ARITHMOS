"""Validated per-slice limits for the scheduler."""

from pathlib import Path
import tomllib


def load_profile(path):
    data = tomllib.loads(Path(path).read_text(encoding="utf8"))
    if (
        set(data) != {"profile", "cases"}
        or type(data["cases"]) is not int
        or not 1 <= data["cases"] <= 10000
    ):
        raise ValueError("invalid profile")
    return data


def profiles():
    out = {}
    for name in ("ultra-low", "low", "balanced", "high", "maximum", "default"):
        data = load_profile(Path(__file__).with_name(name + ".toml"))
        if name == "default":
            if out.get(data["profile"]) != data["cases"]:
                raise ValueError("unknown default")
            return out, data["profile"]
        if data["profile"] != name.replace("-", "_").upper():
            raise ValueError("profile name mismatch")
        out[data["profile"]] = data["cases"]


PROFILES, DEFAULT_PROFILE = profiles()
