"""Shift-based OPC UA to Excel data logger (shifts start at 06:00, 13:00, and 22:00)."""

import asyncio
from dataclasses import dataclass
from datetime import datetime, time, timedelta
import logging
import os
from pathlib import Path
import signal
from zoneinfo import ZoneInfo

from asyncua import Client, ua
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("data-logger")

NAMESPACE_URI = "urn:areml:opcua:simulator"
BASE_HEADERS = ["Timestamp", "Shift", "ShiftStart", "ShiftEnd"]


@dataclass(frozen=True)
class ShiftWindow:
    """Represents a single shift window and its output Excel file path."""

    shift_date: str
    name: str
    start: datetime
    end: datetime

    @property
    def filename(self) -> str:
        return f"shift_log_{self.shift_date}_{self.name}.xlsx"


def get_shift_window(now: datetime) -> ShiftWindow:
    """Return the active ShiftWindow for `now` using shift starts at 06:00, 13:00, 22:00."""
    tz = now.tzinfo
    current_date = now.date()
    hour = now.hour

    if 6 <= hour < 13:
        start = datetime.combine(current_date, time(6, 0), tzinfo=tz)
        end = datetime.combine(current_date, time(13, 0), tzinfo=tz)
        return ShiftWindow(current_date.isoformat(), "Shift1_0600-1300", start, end)

    if 13 <= hour < 22:
        start = datetime.combine(current_date, time(13, 0), tzinfo=tz)
        end = datetime.combine(current_date, time(22, 0), tzinfo=tz)
        return ShiftWindow(current_date.isoformat(), "Shift2_1300-2200", start, end)

    if hour >= 22:
        start = datetime.combine(current_date, time(22, 0), tzinfo=tz)
        end = datetime.combine(current_date + timedelta(days=1), time(6, 0), tzinfo=tz)
        return ShiftWindow(current_date.isoformat(), "Shift3_2200-0600", start, end)

    # 00:00 to 05:59 belongs to the Shift 3 that started yesterday at 22:00.
    prev_date = current_date - timedelta(days=1)
    start = datetime.combine(prev_date, time(22, 0), tzinfo=tz)
    end = datetime.combine(current_date, time(6, 0), tzinfo=tz)
    return ShiftWindow(prev_date.isoformat(), "Shift3_2200-0600", start, end)


class ShiftExcelWriter:
    """Manages an active shift Excel workbook with dynamic columns and atomic flushes."""

    def __init__(self, log_dir: Path, shift: ShiftWindow, tz_name: str) -> None:
        self.log_dir = log_dir
        self.shift = shift
        self.tz_name = tz_name
        self.path = log_dir / shift.filename
        self.dirty_rows = 0
        self.columns: list[str] = list(BASE_HEADERS)
        self.workbook = self._open_or_create()

    def _open_or_create(self) -> Workbook:
        self.log_dir.mkdir(parents=True, exist_ok=True)
        if self.path.exists():
            logger.info("Resuming existing shift workbook: %s", self.path)
            wb = load_workbook(self.path)
            if "DataLog" not in wb.sheetnames:
                self._init_datalog_sheet(wb.active)
            else:
                ws = wb["DataLog"]
                existing_headers = [
                    ws.cell(row=1, column=c).value
                    for c in range(1, ws.max_column + 1)
                    if ws.cell(row=1, column=c).value
                ]
                if existing_headers:
                    self.columns = [str(h) for h in existing_headers]
                else:
                    self._init_datalog_sheet(ws)
            if "ShiftSummary" not in wb.sheetnames:
                wb.create_sheet("ShiftSummary")
            return wb

        logger.info("Creating new shift workbook: %s", self.path)
        wb = Workbook()
        ws = wb.active
        self._init_datalog_sheet(ws)
        wb.create_sheet("ShiftSummary")
        self._update_summary(wb)
        try:
            self._atomic_save(wb)
        except OSError as exc:
            logger.warning("Initial save deferred for %s: %s", self.path.name, exc)
        return wb

    def _style_header_cell(self, ws, col_idx: int, title: str) -> None:
        cell = ws.cell(row=1, column=col_idx, value=title)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
        ws.column_dimensions[cell.column_letter].width = max(len(title) + 4, 18)

    def _init_datalog_sheet(self, ws) -> None:
        ws.title = "DataLog"
        self.columns = list(BASE_HEADERS)
        for col_idx, header in enumerate(self.columns, start=1):
            self._style_header_cell(ws, col_idx, header)
        ws.freeze_panes = "A2"

    def ensure_tag_columns(self, tag_names: list[str]) -> None:
        ws = self.workbook["DataLog"]
        for tag_name in tag_names:
            if tag_name not in self.columns:
                self.columns.append(tag_name)
                self._style_header_cell(ws, len(self.columns), tag_name)

    def append_row(self, timestamp: datetime, tag_values: dict[str, object]) -> None:
        self.ensure_tag_columns(list(tag_values.keys()))
        ws = self.workbook["DataLog"]
        row = [
            timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            self.shift.name,
            self.shift.start.strftime("%Y-%m-%d %H:%M:%S"),
            self.shift.end.strftime("%Y-%m-%d %H:%M:%S"),
        ]
        for col_name in self.columns[len(BASE_HEADERS) :]:
            row.append(tag_values.get(col_name, ""))
        ws.append(row)
        self.dirty_rows += 1

    def _update_summary(self, wb: Workbook) -> None:
        ws = wb["ShiftSummary"]
        ws.delete_rows(1, ws.max_row + 1)
        data_ws = wb["DataLog"]
        total_samples = max(data_ws.max_row - 1, 0)
        first_ts = data_ws.cell(row=2, column=1).value if total_samples > 0 else "N/A"
        last_ts = (
            data_ws.cell(row=data_ws.max_row, column=1).value
            if total_samples > 0
            else "N/A"
        )

        rows = [
            ("Shift Name", self.shift.name),
            ("Shift Date", self.shift.shift_date),
            ("Timezone", self.tz_name),
            ("Shift Start", self.shift.start.strftime("%Y-%m-%d %H:%M:%S")),
            ("Shift End", self.shift.end.strftime("%Y-%m-%d %H:%M:%S")),
            ("First Sample", first_ts),
            ("Last Sample", last_ts),
            ("Total Samples", total_samples),
            ("Tracked Tags", max(len(self.columns) - len(BASE_HEADERS), 0)),
        ]
        for r in rows:
            ws.append(list(r))
        ws.column_dimensions["A"].width = 20
        ws.column_dimensions["B"].width = 28

    def _atomic_save(self, wb: Workbook) -> None:
        tmp_path = self.path.with_suffix(".xlsx.tmp")
        wb.save(tmp_path)
        os.replace(tmp_path, self.path)

    def flush(self, force: bool = False) -> None:
        if not force and self.dirty_rows == 0:
            return
        self._update_summary(self.workbook)
        try:
            self._atomic_save(self.workbook)
            self.dirty_rows = 0
            logger.debug("Flushed %s", self.path.name)
        except OSError as exc:
            logger.warning(
                "Could not write %s (file may be open in Excel): %s. Will retry on next flush.",
                self.path.name,
                exc,
            )


async def discover_simulation_tags(client: Client, idx: int) -> list[tuple[str, object]]:
    """Browse Objects/Simulation/<Category>/<Tag> and return sorted (label, node) pairs."""
    sim_node = await client.nodes.objects.get_child_from_string(f"{idx}:Simulation")
    category_nodes = await sim_node.get_children()
    discovered: list[tuple[str, object]] = []

    for cat_node in category_nodes:
        cat_browse = await cat_node.read_browse_name()
        cat_name = cat_browse.Name
        var_nodes = await cat_node.get_children()
        for var_node in var_nodes:
            node_class = await var_node.read_node_class()
            if node_class != ua.NodeClass.Variable:
                continue
            var_browse = await var_node.read_browse_name()
            discovered.append((f"{cat_name}.{var_browse.Name}", var_node))

    return discovered


async def run() -> None:
    """Poll the OPC UA server on schedule and log samples into shift Excel workbooks."""
    endpoint = os.getenv(
        "OPCUA_ENDPOINT", "opc.tcp://opcua-server:4840/freeopcua/server/"
    )
    log_dir = Path(os.getenv("LOG_DIR", "/logs"))
    sample_interval = float(os.getenv("LOG_INTERVAL_SECONDS", "5.0"))
    flush_interval = float(os.getenv("EXCEL_FLUSH_INTERVAL_SECONDS", "15.0"))
    tz_name = os.getenv("TZ", "Asia/Kolkata")
    tz = ZoneInfo(tz_name)

    stop_event = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, stop_event.set)
        except NotImplementedError:
            pass

    now = datetime.now(tz)
    writer = ShiftExcelWriter(log_dir, get_shift_window(now), tz_name)
    last_flush = loop.time()

    try:
        while not stop_event.is_set():
            try:
                logger.info("Connecting to OPC UA server at %s", endpoint)
                async with Client(url=endpoint) as client:
                    idx = await client.get_namespace_index(NAMESPACE_URI)
                    logger.info("Connected (ns=%d). Logging every %.1fs.", idx, sample_interval)

                    while not stop_event.is_set():
                        now = datetime.now(tz)
                        active_shift = get_shift_window(now)
                        if active_shift != writer.shift:
                            logger.info(
                                "Shift ended (%s). Finalizing %s and rolling over to %s.",
                                writer.shift.name,
                                writer.path.name,
                                active_shift.filename,
                            )
                            writer.flush(force=True)
                            writer = ShiftExcelWriter(log_dir, active_shift, tz_name)
                            last_flush = loop.time()

                        discovered = await discover_simulation_tags(client, idx)
                        if discovered:
                            labels = [label for label, _ in discovered]
                            nodes = [node for _, node in discovered]
                            values = await client.read_values(nodes)
                            tag_values = dict(zip(labels, values))
                            writer.append_row(now, tag_values)

                        monotonic_now = loop.time()
                        if monotonic_now - last_flush >= flush_interval:
                            writer.flush()
                            last_flush = monotonic_now

                        try:
                            await asyncio.wait_for(
                                stop_event.wait(), timeout=sample_interval
                            )
                        except asyncio.TimeoutError:
                            pass
            except Exception as exc:
                logger.warning("OPC UA connection/read error: %s. Retrying in 5s...", exc)
                writer.flush()
                try:
                    await asyncio.wait_for(stop_event.wait(), timeout=5.0)
                except asyncio.TimeoutError:
                    pass
    finally:
        logger.info("Shutting down data logger; flushing final workbook state...")
        writer.flush(force=True)


if __name__ == "__main__":
    asyncio.run(run())
