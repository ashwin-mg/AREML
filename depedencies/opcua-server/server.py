"""Dynamic OPC UA simulator server with HTTP API and Web UI."""

import asyncio
from datetime import datetime, time, timedelta
import json
import logging
import math
import os
from pathlib import Path
import random
import re
import signal
from typing import Any
from zoneinfo import ZoneInfo

from aiohttp import web
from asyncua import Server, ua

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("opcua-server")

NAMESPACE_URI = "urn:areml:opcua:simulator"
CATEGORIES = ("Counter", "Memory", "Random", "Analog")
DATA_TYPES: dict[str, ua.VariantType] = {
    "Int32": ua.VariantType.Int32,
    "Int64": ua.VariantType.Int64,
    "Float": ua.VariantType.Float,
    "Double": ua.VariantType.Double,
    "Boolean": ua.VariantType.Boolean,
    "String": ua.VariantType.String,
}
WAVEFORMS = ("sine", "triangle", "ramp")
TAG_NAME_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_.-]{0,63}$")

DEFAULT_TAGS: list[dict[str, Any]] = [
    {
        "name": "CycleCounter",
        "category": "Counter",
        "data_type": "Int64",
        "value": 0,
        "min": 0,
        "max": 100000,
        "step": 1,
        "period": 1.0,
        "probability": 0.5,
        "choices": "0,1",
        "waveform": "ramp",
        "enabled": True,
    },
    {
        "name": "BatchCounter",
        "category": "Counter",
        "data_type": "Int32",
        "value": 0,
        "min": 0,
        "max": 10000,
        "step": 1,
        "period": 5.0,
        "probability": 0.5,
        "choices": "0,1",
        "waveform": "ramp",
        "enabled": True,
    },
    {
        "name": "MemoryInt",
        "category": "Memory",
        "data_type": "Int64",
        "value": 0,
        "min": 0,
        "max": 100,
        "step": 1,
        "period": 1.0,
        "probability": 0.5,
        "choices": "",
        "waveform": "sine",
        "enabled": True,
    },
    {
        "name": "MemoryFloat",
        "category": "Memory",
        "data_type": "Double",
        "value": 25.5,
        "min": 0,
        "max": 100,
        "step": 1,
        "period": 1.0,
        "probability": 0.5,
        "choices": "",
        "waveform": "sine",
        "enabled": True,
    },
    {
        "name": "MemoryBool",
        "category": "Memory",
        "data_type": "Boolean",
        "value": False,
        "min": 0,
        "max": 1,
        "step": 1,
        "period": 1.0,
        "probability": 0.5,
        "choices": "",
        "waveform": "sine",
        "enabled": True,
    },
    {
        "name": "MemoryString",
        "category": "Memory",
        "data_type": "String",
        "value": "READY",
        "min": 0,
        "max": 1,
        "step": 1,
        "period": 1.0,
        "probability": 0.5,
        "choices": "",
        "waveform": "sine",
        "enabled": True,
    },
    {
        "name": "MachineRunning",
        "category": "Random",
        "data_type": "Boolean",
        "value": True,
        "min": 0,
        "max": 1,
        "step": 1,
        "period": 2.0,
        "probability": 0.8,
        "choices": "RUN,IDLE,WARN,FAULT",
        "waveform": "sine",
        "enabled": True,
    },
    {
        "name": "FaultAlarm",
        "category": "Random",
        "data_type": "Boolean",
        "value": False,
        "min": 0,
        "max": 1,
        "step": 1,
        "period": 2.0,
        "probability": 0.15,
        "choices": "OK,WARN,FAULT",
        "waveform": "sine",
        "enabled": True,
    },
    {
        "name": "RandomLoad",
        "category": "Random",
        "data_type": "Double",
        "value": 50.0,
        "min": 10.0,
        "max": 95.0,
        "step": 1,
        "period": 2.0,
        "probability": 0.5,
        "choices": "LOW,MEDIUM,HIGH",
        "waveform": "sine",
        "enabled": True,
    },
    {
        "name": "Temperature",
        "category": "Analog",
        "data_type": "Double",
        "value": 45.0,
        "min": 20.0,
        "max": 85.0,
        "step": 1,
        "period": 30.0,
        "probability": 0.5,
        "choices": "",
        "waveform": "sine",
        "enabled": True,
    },
    {
        "name": "Pressure",
        "category": "Analog",
        "data_type": "Float",
        "value": 5.0,
        "min": 0.0,
        "max": 10.0,
        "step": 1,
        "period": 20.0,
        "probability": 0.5,
        "choices": "",
        "waveform": "triangle",
        "enabled": True,
    },
    {
        "name": "MotorSpeedRPM",
        "category": "Analog",
        "data_type": "Int32",
        "value": 900,
        "min": 0,
        "max": 1800,
        "step": 1,
        "period": 40.0,
        "probability": 0.5,
        "choices": "",
        "waveform": "ramp",
        "enabled": True,
    },
]


def coerce_value(value: Any, data_type: str) -> Any:
    """Coerce an arbitrary input value into the target OPC UA Python type."""
    if data_type == "Boolean":
        if isinstance(value, bool):
            return value
        if isinstance(value, (int, float)):
            return value != 0
        if isinstance(value, str):
            return value.strip().lower() in ("true", "1", "yes", "on", "y")
        return bool(value)

    if data_type == "Int32":
        try:
            num = int(float(value))
        except (TypeError, ValueError):
            num = 0
        return max(-2147483648, min(2147483647, num))

    if data_type == "Int64":
        try:
            num = int(float(value))
        except (TypeError, ValueError):
            num = 0
        return max(-9223372036854775808, min(9223372036854775807, num))

    if data_type in ("Float", "Double"):
        try:
            num = float(value)
        except (TypeError, ValueError):
            num = 0.0
        return round(num, 4)

    if data_type == "String":
        return "" if value is None else str(value)

    raise ValueError(f"Unsupported data type: {data_type}")


def get_active_shift_info(tz_name: str) -> dict[str, str]:
    """Return current shift name and window using shift starts 06:00, 13:00, 22:00."""
    try:
        tz = ZoneInfo(tz_name)
    except Exception:
        tz = ZoneInfo("UTC")
        tz_name = "UTC"

    now = datetime.now(tz)
    d = now.date()
    h = now.hour
    if 6 <= h < 13:
        name = "Shift1_0600-1300"
        start = datetime.combine(d, time(6, 0), tzinfo=tz)
        end = datetime.combine(d, time(13, 0), tzinfo=tz)
        sdate = d.isoformat()
    elif 13 <= h < 22:
        name = "Shift2_1300-2200"
        start = datetime.combine(d, time(13, 0), tzinfo=tz)
        end = datetime.combine(d, time(22, 0), tzinfo=tz)
        sdate = d.isoformat()
    elif h >= 22:
        name = "Shift3_2200-0600"
        start = datetime.combine(d, time(22, 0), tzinfo=tz)
        end = datetime.combine(d + timedelta(days=1), time(6, 0), tzinfo=tz)
        sdate = d.isoformat()
    else:
        prev = d - timedelta(days=1)
        name = "Shift3_2200-0600"
        start = datetime.combine(prev, time(22, 0), tzinfo=tz)
        end = datetime.combine(d, time(6, 0), tzinfo=tz)
        sdate = prev.isoformat()

    return {
        "timezone": tz_name,
        "shift_name": name,
        "shift_date": sdate,
        "shift_start": start.strftime("%Y-%m-%d %H:%M:%S"),
        "shift_end": end.strftime("%Y-%m-%d %H:%M:%S"),
        "expected_log_file": f"shift_log_{sdate}_{name}.xlsx",
    }


class TagManager:
    """Manages dynamic OPC UA nodes, tag configs, persistence, and simulation."""

    def __init__(self, config_path: Path) -> None:
        self.config_path = config_path
        self.server = Server()
        self.idx: int = 2
        self.folders: dict[str, Any] = {}
        self.tags: dict[str, dict[str, Any]] = {}
        self.nodes: dict[str, Any] = {}
        self.counter_steps: dict[str, float] = {}
        self.last_tick_at: dict[str, float] = {}
        self.start_time: float = 0.0
        self.lock = asyncio.Lock()

    async def init(self) -> None:
        endpoint = os.getenv(
            "OPCUA_BIND_URL", "opc.tcp://0.0.0.0:4840/freeopcua/server/"
        )
        server_name = os.getenv("OPCUA_SERVER_NAME", "AREML OPC UA Simulator")

        await self.server.init()
        self.server.set_endpoint(endpoint)
        self.server.set_server_name(server_name)
        self.server.set_security_policy([ua.SecurityPolicyType.NoSecurity])

        self.idx = await self.server.register_namespace(NAMESPACE_URI)
        sim_folder = await self.server.nodes.objects.add_folder(
            ua.NodeId("Simulation", self.idx), "Simulation"
        )
        for category in CATEGORIES:
            self.folders[category] = await sim_folder.add_folder(
                ua.NodeId(category, self.idx), category
            )

        loaded = self._load_config()
        for spec in loaded:
            await self._create_tag_unlocked(spec, persist=False)
        self._save_config()
        logger.info(
            "Initialized OPC UA server at %s (ns=%d, tags=%d)",
            endpoint,
            self.idx,
            len(self.tags),
        )

    def _load_config(self) -> list[dict[str, Any]]:
        if self.config_path.exists():
            try:
                raw = json.loads(self.config_path.read_text(encoding="utf-8"))
                if isinstance(raw, list) and raw:
                    return raw
            except (OSError, json.JSONDecodeError) as exc:
                logger.warning("Failed to load %s (%s); using defaults.", self.config_path, exc)
        return [dict(item) for item in DEFAULT_TAGS]

    def _save_config(self) -> None:
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.config_path.with_suffix(".json.tmp")
        payload = [self._serializable_tag(tag) for tag in self.tags.values()]
        tmp.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        os.replace(tmp, self.config_path)

    def _serializable_tag(self, tag: dict[str, Any]) -> dict[str, Any]:
        return {
            "name": tag["name"],
            "category": tag["category"],
            "data_type": tag["data_type"],
            "value": tag["value"],
            "min": tag["min"],
            "max": tag["max"],
            "step": tag["step"],
            "period": tag["period"],
            "probability": tag["probability"],
            "choices": tag["choices"],
            "waveform": tag["waveform"],
            "enabled": tag["enabled"],
        }

    def _normalize_spec(self, payload: dict[str, Any], existing: dict[str, Any] | None = None) -> dict[str, Any]:
        base = dict(existing) if existing else {
            "name": "",
            "category": "Memory",
            "data_type": "Double",
            "value": 0,
            "min": 0.0,
            "max": 100.0,
            "step": 1.0,
            "period": 1.0,
            "probability": 0.5,
            "choices": "RUN,IDLE,WARN,FAULT",
            "waveform": "sine",
            "enabled": True,
        }

        name = str(payload.get("name", base["name"])).strip()
        if not TAG_NAME_RE.match(name):
            raise ValueError(
                "Tag name must start with a letter or underscore and use only letters, digits, _, ., -"
            )

        category = str(payload.get("category", base["category"])).strip()
        if category not in CATEGORIES:
            raise ValueError(f"Category must be one of: {', '.join(CATEGORIES)}")

        data_type = str(payload.get("data_type", base["data_type"])).strip()
        if data_type not in DATA_TYPES:
            raise ValueError(f"Data type must be one of: {', '.join(DATA_TYPES)}")

        waveform = str(payload.get("waveform", base["waveform"])).strip().lower()
        if waveform not in WAVEFORMS:
            waveform = "sine"

        min_val = float(payload.get("min", base["min"]))
        max_val = float(payload.get("max", base["max"]))
        if max_val < min_val:
            min_val, max_val = max_val, min_val

        step = float(payload.get("step", base["step"]))
        period = max(0.2, float(payload.get("period", base["period"])))
        probability = min(1.0, max(0.0, float(payload.get("probability", base["probability"]))))
        choices = str(payload.get("choices", base["choices"]))
        enabled = bool(payload.get("enabled", base["enabled"]))
        raw_value = payload.get("value", base["value"])
        value = coerce_value(raw_value, data_type)

        return {
            "id": f"{category}.{name}",
            "name": name,
            "category": category,
            "data_type": data_type,
            "value": value,
            "min": min_val,
            "max": max_val,
            "step": step,
            "period": period,
            "probability": probability,
            "choices": choices,
            "waveform": waveform,
            "enabled": enabled,
        }

    async def _create_tag_unlocked(self, payload: dict[str, Any], persist: bool = True) -> dict[str, Any]:
        spec = self._normalize_spec(payload)
        tag_id = spec["id"]
        if tag_id in self.tags:
            raise ValueError(f"Tag '{tag_id}' already exists.")

        node = await self.folders[spec["category"]].add_variable(
            ua.NodeId(tag_id, self.idx),
            spec["name"],
            spec["value"],
            DATA_TYPES[spec["data_type"]],
        )
        if spec["category"] in ("Memory", "Counter"):
            await node.set_writable()

        self.tags[tag_id] = spec
        self.nodes[tag_id] = node
        self.counter_steps[tag_id] = 0.0
        self.last_tick_at[tag_id] = 0.0
        if persist:
            self._save_config()
        return spec

    async def create_tag(self, payload: dict[str, Any]) -> dict[str, Any]:
        async with self.lock:
            return await self._create_tag_unlocked(payload, persist=True)

    async def update_tag(self, tag_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        async with self.lock:
            if tag_id not in self.tags:
                raise KeyError(f"Tag '{tag_id}' not found.")

            current = self.tags[tag_id]
            updated = self._normalize_spec(payload, existing=current)
            new_id = updated["id"]

            if new_id != tag_id and new_id in self.tags:
                raise ValueError(f"Tag '{new_id}' already exists.")

            needs_node_rebuild = (
                new_id != tag_id
                or updated["data_type"] != current["data_type"]
                or updated["category"] != current["category"]
            )

            if needs_node_rebuild:
                old_node = self.nodes.pop(tag_id)
                await self.server.delete_nodes([old_node])
                del self.tags[tag_id]
                self.counter_steps.pop(tag_id, None)
                self.last_tick_at.pop(tag_id, None)

                new_node = await self.folders[updated["category"]].add_variable(
                    ua.NodeId(new_id, self.idx),
                    updated["name"],
                    updated["value"],
                    DATA_TYPES[updated["data_type"]],
                )
                if updated["category"] in ("Memory", "Counter"):
                    await new_node.set_writable()
                self.tags[new_id] = updated
                self.nodes[new_id] = new_node
                self.counter_steps[new_id] = 0.0
                self.last_tick_at[new_id] = 0.0
            else:
                self.tags[tag_id] = updated
                if "value" in payload:
                    await self.nodes[tag_id].write_value(
                        updated["value"], varianttype=DATA_TYPES[updated["data_type"]]
                    )

            self._save_config()
            return updated

    async def write_tag_value(self, tag_id: str, raw_value: Any) -> dict[str, Any]:
        async with self.lock:
            if tag_id not in self.tags:
                raise KeyError(f"Tag '{tag_id}' not found.")
            tag = self.tags[tag_id]
            coerced = coerce_value(raw_value, tag["data_type"])
            tag["value"] = coerced
            if (
                tag["category"] == "Counter"
                and isinstance(coerced, (int, float))
                and not isinstance(coerced, bool)
            ):
                self.counter_steps[tag_id] = float(coerced)
            await self.nodes[tag_id].write_value(
                coerced, varianttype=DATA_TYPES[tag["data_type"]]
            )
            self._save_config()
            return tag

    async def delete_tag(self, tag_id: str) -> None:
        async with self.lock:
            if tag_id not in self.tags:
                raise KeyError(f"Tag '{tag_id}' not found.")
            node = self.nodes.pop(tag_id)
            await self.server.delete_nodes([node])
            del self.tags[tag_id]
            self.counter_steps.pop(tag_id, None)
            self.last_tick_at.pop(tag_id, None)
            self._save_config()

    async def list_tags(self, category: str | None = None) -> list[dict[str, Any]]:
        async with self.lock:
            items: list[dict[str, Any]] = []
            for tag_id, tag in self.tags.items():
                if category and tag["category"] != category:
                    continue
                node = self.nodes[tag_id]
                try:
                    live_val = await node.read_value()
                    tag["value"] = live_val
                except Exception:
                    live_val = tag["value"]
                item = dict(tag)
                item["value"] = live_val
                item["node_id"] = f"ns={self.idx};s={tag_id}"
                item["writable"] = tag["category"] in ("Memory", "Counter")
                items.append(item)
            return items

    async def step_simulation(self, now_monotonic: float) -> None:
        async with self.lock:
            if self.start_time == 0.0:
                self.start_time = now_monotonic
            elapsed = now_monotonic - self.start_time

            for tag_id, tag in self.tags.items():
                node = self.nodes[tag_id]
                category = tag["category"]
                data_type = tag["data_type"]

                if category == "Memory":
                    try:
                        tag["value"] = await node.read_value()
                    except Exception:
                        pass
                    continue

                if not tag["enabled"]:
                    continue

                period = max(0.2, float(tag["period"]))
                if category in ("Counter", "Random"):
                    last = self.last_tick_at.get(tag_id, 0.0)
                    if now_monotonic - last < period:
                        continue
                    self.last_tick_at[tag_id] = now_monotonic

                if category == "Counter":
                    next_val = self._compute_counter(tag_id, tag, node)
                elif category == "Random":
                    next_val = self._compute_random(tag)
                elif category == "Analog":
                    next_val = self._compute_analog(tag, elapsed)
                else:
                    continue

                coerced = coerce_value(next_val, data_type)
                tag["value"] = coerced
                await node.write_value(coerced, varianttype=DATA_TYPES[data_type])

    def _compute_counter(self, tag_id: str, tag: dict[str, Any], node: Any) -> Any:
        data_type = tag["data_type"]
        step_num = self.counter_steps.get(tag_id, 0.0) + float(tag["step"] or 1.0)
        min_v = float(tag["min"])
        max_v = float(tag["max"])
        if max_v > min_v:
            span = max_v - min_v
            if step_num > max_v:
                step_num = min_v + ((step_num - min_v) % (span + 1 if data_type in ("Int32", "Int64") else span))
        self.counter_steps[tag_id] = step_num

        if data_type == "Boolean":
            return int(step_num) % 2 == 1
        if data_type == "String":
            return f"CNT-{int(step_num):04d}"
        if data_type in ("Int32", "Int64"):
            return int(round(step_num))
        return round(step_num, 4)

    def _compute_random(self, tag: dict[str, Any]) -> Any:
        data_type = tag["data_type"]
        min_v = float(tag["min"])
        max_v = float(tag["max"])

        if data_type == "Boolean":
            return random.random() < float(tag["probability"])
        if data_type == "String":
            choices = [c.strip() for c in str(tag["choices"]).split(",") if c.strip()]
            if not choices:
                choices = ["RUN", "IDLE", "WARN", "FAULT"]
            return random.choice(choices)
        if data_type in ("Int32", "Int64"):
            lo, hi = int(round(min_v)), int(round(max_v))
            return random.randint(min(lo, hi), max(lo, hi))
        return round(random.uniform(min_v, max_v), 3)

    def _compute_analog(self, tag: dict[str, Any], elapsed: float) -> Any:
        data_type = tag["data_type"]
        min_v = float(tag["min"])
        max_v = float(tag["max"])
        period = max(1.0, float(tag["period"]))
        phase = (elapsed % period) / period
        waveform = tag["waveform"]

        if waveform == "triangle":
            norm = 2.0 * phase if phase < 0.5 else 2.0 * (1.0 - phase)
        elif waveform == "ramp":
            norm = phase
        else:
            norm = 0.5 * (1.0 + math.sin(2.0 * math.pi * phase))

        val = min_v + norm * (max_v - min_v)
        if data_type == "Boolean":
            midpoint = (min_v + max_v) / 2.0
            return val >= midpoint
        if data_type == "String":
            return f"{val:.2f}"
        if data_type in ("Int32", "Int64"):
            return int(round(val))
        return round(val, 3)


def build_web_app(manager: TagManager) -> web.Application:
    """Create aiohttp application serving the UI and tag management REST API."""
    static_dir = Path(__file__).parent / "static"

    async def index(_: web.Request) -> web.FileResponse:
        return web.FileResponse(static_dir / "index.html")

    async def health(_: web.Request) -> web.Response:
        return web.json_response({"status": "ok", "tag_count": len(manager.tags)})

    async def get_tags(request: web.Request) -> web.Response:
        category = request.query.get("category")
        if category and category not in CATEGORIES:
            return web.json_response({"error": "Invalid category"}, status=400)
        tags = await manager.list_tags(category=category)
        return web.json_response({"tags": tags})

    async def create_tag(request: web.Request) -> web.Response:
        try:
            payload = await request.json()
            tag = await manager.create_tag(payload)
            return web.json_response({"tag": tag}, status=201)
        except ValueError as exc:
            return web.json_response({"error": str(exc)}, status=400)

    async def update_tag(request: web.Request) -> web.Response:
        tag_id = request.match_info["tag_id"]
        try:
            payload = await request.json()
            tag = await manager.update_tag(tag_id, payload)
            return web.json_response({"tag": tag})
        except KeyError as exc:
            return web.json_response({"error": str(exc)}, status=404)
        except ValueError as exc:
            return web.json_response({"error": str(exc)}, status=400)

    async def write_tag(request: web.Request) -> web.Response:
        tag_id = request.match_info["tag_id"]
        try:
            payload = await request.json()
            if "value" not in payload:
                return web.json_response({"error": "Missing 'value' field"}, status=400)
            tag = await manager.write_tag_value(tag_id, payload["value"])
            return web.json_response({"tag": tag})
        except KeyError as exc:
            return web.json_response({"error": str(exc)}, status=404)
        except ValueError as exc:
            return web.json_response({"error": str(exc)}, status=400)

    async def delete_tag(request: web.Request) -> web.Response:
        tag_id = request.match_info["tag_id"]
        try:
            await manager.delete_tag(tag_id)
            return web.json_response({"deleted": tag_id})
        except KeyError as exc:
            return web.json_response({"error": str(exc)}, status=404)

    async def get_config(_: web.Request) -> web.Response:
        tz_name = os.getenv("TZ", "Asia/Kolkata")
        mssql_db = os.getenv("MSSQL_DB_NAME", "IgnitionDB")
        mssql_port = os.getenv("MSSQL_PORT", "1433")
        opcua_port = os.getenv("OPCUA_PORT", "4840")
        ui_port = os.getenv("OPCUA_UI_PORT", "8090")
        main_http = os.getenv("IGNITION_MAIN_HTTP_PORT", "8088")
        main_https = os.getenv("IGNITION_MAIN_HTTPS_PORT", "8043")
        main_gan = os.getenv("IGNITION_MAIN_GAN_PORT", "8060")
        edge_http = os.getenv("IGNITION_EDGE_HTTP_PORT", "8089")
        edge_https = os.getenv("IGNITION_EDGE_HTTPS_PORT", "8044")
        edge_gan = os.getenv("IGNITION_EDGE_GAN_PORT", "8061")

        return web.json_response(
            {
                "categories": list(CATEGORIES),
                "data_types": list(DATA_TYPES.keys()),
                "waveforms": list(WAVEFORMS),
                "opcua": {
                    "internal_endpoint": "opc.tcp://opcua-server:4840/freeopcua/server/",
                    "host_endpoint": f"opc.tcp://localhost:{opcua_port}/freeopcua/server/",
                    "ui_url": f"http://localhost:{ui_port}",
                    "security_policy": "None (Anonymous)",
                    "namespace_uri": NAMESPACE_URI,
                    "namespace_index": manager.idx,
                    "root_folder": "Objects -> Simulation -> {Counter, Memory, Random, Analog}",
                    "tag_count": len(manager.tags),
                },
                "ignition_main": {
                    "version": os.getenv("IGNITION_MAIN_IMAGE_TAG", "8.3.8"),
                    "edition": "standard",
                    "host_http_url": f"http://localhost:{main_http}",
                    "host_https_url": f"https://localhost:{main_https}",
                    "internal_hostname": "ignition-main",
                    "internal_ports": "8088 (HTTP), 8043 (HTTPS), 8060 (GAN)",
                    "host_gan_port": main_gan,
                    "admin_username": os.getenv("GATEWAY_ADMIN_USERNAME", "admin"),
                    "password_note": "Configured in depedencies/.env (GATEWAY_ADMIN_PASSWORD)",
                },
                "ignition_edge": {
                    "version": os.getenv("IGNITION_EDGE_IMAGE_TAG", "latest"),
                    "edition": "edge",
                    "host_http_url": f"http://localhost:{edge_http}",
                    "host_https_url": f"https://localhost:{edge_https}",
                    "internal_hostname": "ignition-edge",
                    "internal_ports": "8088 (HTTP), 8043 (HTTPS), 8060 (GAN)",
                    "host_gan_port": edge_gan,
                    "admin_username": os.getenv("GATEWAY_ADMIN_USERNAME", "admin"),
                    "password_note": "Configured in depedencies/.env (GATEWAY_ADMIN_PASSWORD)",
                },
                "mssql": {
                    "image_tag": os.getenv("MSSQL_IMAGE_TAG", "2022-latest"),
                    "internal_host": "mssql:1433",
                    "host_address": f"localhost,{mssql_port}",
                    "database": mssql_db,
                    "username": "sa",
                    "password_note": "Configured in depedencies/.env (MSSQL_SA_PASSWORD)",
                    "jdbc_url": f"jdbc:sqlserver://mssql:1433;databaseName={mssql_db};encrypt=true;trustServerCertificate=true",
                },
                "data_logger": {
                    "shift_starts": ["06:00", "13:00", "22:00"],
                    "sample_interval_seconds": float(os.getenv("LOG_INTERVAL_SECONDS", "5.0")),
                    "flush_interval_seconds": float(os.getenv("EXCEL_FLUSH_INTERVAL_SECONDS", "15.0")),
                    "host_log_folder": "./depedencies/logs/",
                    "active_shift": get_active_shift_info(tz_name),
                },
            }
        )

    app = web.Application()
    app.router.add_get("/", index)
    app.router.add_get("/api/health", health)
    app.router.add_get("/api/tags", get_tags)
    app.router.add_post("/api/tags", create_tag)
    app.router.add_put("/api/tags/{tag_id}", update_tag)
    app.router.add_post("/api/tags/{tag_id}/write", write_tag)
    app.router.add_delete("/api/tags/{tag_id}", delete_tag)
    app.router.add_get("/api/config", get_config)
    return app


async def run() -> None:
    """Start OPC UA server, HTTP UI/API server, and simulation loop."""
    config_path = Path(os.getenv("OPCUA_CONFIG_PATH", "/data/tags_config.json"))
    tick_interval = float(os.getenv("OPCUA_TICK_SECONDS", "0.5"))
    ui_port = int(os.getenv("OPCUA_UI_PORT_INTERNAL", "8080"))

    manager = TagManager(config_path)
    await manager.init()

    app = build_web_app(manager)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", ui_port)
    await site.start()
    logger.info("Web UI listening on http://0.0.0.0:%d", ui_port)

    stop_event = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, stop_event.set)
        except NotImplementedError:
            pass

    try:
        async with manager.server:
            logger.info("OPC UA server is running.")
            while not stop_event.is_set():
                await manager.step_simulation(loop.time())
                try:
                    await asyncio.wait_for(stop_event.wait(), timeout=tick_interval)
                except asyncio.TimeoutError:
                    pass
    finally:
        await runner.cleanup()


if __name__ == "__main__":
    asyncio.run(run())
