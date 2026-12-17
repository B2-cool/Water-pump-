#!/usr/bin/env python3
"""
Terminal-controlled 5-pump scheduler for Raspberry Pi + DRV8871 drivers.
Uses BCM GPIO numbering via gpiozero.
"""

from datetime import datetime, timedelta
import json
from pathlib import Path
import threading
import time
from gpiozero import DigitalOutputDevice

# BCM GPIO numbers (in1_gpio, in2_gpio) for MC1..MC5:
# Pump 1 (MC1): Blue = GPIO 17, White = GPIO 27
# Pump 2 (MC2): Blue = GPIO 5,  White = GPIO 6
# Pump 3 (MC3): Blue = GPIO 13, White = GPIO 14
# Pump 4 (MC4): Blue = GPIO 23, White = GPIO 24
# Pump 5 (MC5): Blue = GPIO 12, White = GPIO 16
PUMP_PINS = {
    1: (17, 27),   # MC1
    2: (5, 6),     # MC2
    3: (13, 14),   # MC3
    4: (23, 24),   # MC4
    5: (12, 16),   # MC5
}

SCHEDULE_FILE = Path(__file__).with_name("pump_schedule.json")

DEFAULT_SCHEDULE = {
    str(i): {
        "enabled": True,
        "start_time": f"{8 + i:02d}:00",  # HH:MM (24-hour)
        "duration_hours": 2.0,            # Active window length in hours
        "pump_count": 4,                  # How many times to pump in that window
        "pulse_seconds": 3.0,             # How long each single pump pulse runs
    }
    for i in range(1, 6)
}


class PumpHardware:
    def __init__(self, pins_map: dict[int, tuple[int, int]]):
        self.devices: dict[int, tuple[DigitalOutputDevice, DigitalOutputDevice]] = {}
        self.lock = threading.Lock()
        for pump_id, (in1_pin, in2_pin) in pins_map.items():
            in1 = DigitalOutputDevice(in1_pin, initial_value=False)
            in2 = DigitalOutputDevice(in2_pin, initial_value=False)
            self.devices[pump_id] = (in1, in2)

    def set_pump(self, pump_id: int, running: bool) -> None:
        in1, in2 = self.devices[pump_id]
        with self.lock:
            if running:
                in1.on()
                in2.off()
            else:
                in1.off()
                in2.off()

    def pulse(self, pump_id: int, seconds: float) -> None:
        if seconds <= 0:
            return
        try:
            self.set_pump(pump_id, True)
            time.sleep(seconds)
        finally:
            self.set_pump(pump_id, False)

    def stop_all(self) -> None:
        for pump_id in self.devices:
            self.set_pump(pump_id, False)

    def close(self) -> None:
        self.stop_all()
        for in1, in2 in self.devices.values():
            in1.close()
            in2.close()


def load_schedule() -> dict[str, dict]:
    if not SCHEDULE_FILE.exists():
        save_schedule(DEFAULT_SCHEDULE)
        return json.loads(json.dumps(DEFAULT_SCHEDULE))

    with SCHEDULE_FILE.open("r", encoding="utf-8") as f:
        data = json.load(f)

    # Ensure all 5 pumps exist with valid defaults
    merged = json.loads(json.dumps(DEFAULT_SCHEDULE))
    for k, v in data.items():
        if k in merged and isinstance(v, dict):
            merged[k].update(v)
    return merged


def save_schedule(schedule: dict[str, dict]) -> None:
    with SCHEDULE_FILE.open("w", encoding="utf-8") as f:
        json.dump(schedule, f, indent=2)


def compute_today_pulses(cfg: dict, now: datetime) -> list[datetime]:
    """Return scheduled pulse start timestamps for today's active window."""
    if not cfg.get("enabled", True):
        return []

    hour, minute = map(int, cfg["start_time"].split(":"))
    window_start = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
    duration = timedelta(hours=float(cfg["duration_hours"]))
    count = max(0, int(cfg["pump_count"]))

    if count == 0:
        return []
    if count == 1 or duration.total_seconds() <= 0:
        return [window_start]

    step = duration / count
    return [window_start + step * idx for idx in range(count)]


class SchedulerThread(threading.Thread):
    def __init__(self, hw: PumpHardware, get_schedule_fn, log_fn):
        super().__init__(daemon=True)
        self.hw = hw
        self.get_schedule_fn = get_schedule_fn
        self.log_fn = log_fn
        self.stop_event = threading.Event()
        self.fired_keys: set[str] = set()
        self.active_lock = threading.Lock()
        self.active_threads: list[threading.Thread] = []

    def stop(self) -> None:
        self.stop_event.set()

    def _run_pulse_async(self, pump_id: int, seconds: float, label: str) -> None:
        def worker():
            self.log_fn(f"[RUN] Pump {pump_id} ({label}) for {seconds:.1f}s")
            try:
                self.hw.pulse(pump_id, seconds)
            finally:
                self.log_fn(f"[DONE] Pump {pump_id} stopped")

        t = threading.Thread(target=worker, daemon=True)
        t.start()
        with self.active_lock:
            self.active_threads = [th for th in self.active_threads if th.is_alive()]
            self.active_threads.append(t)

    def run(self) -> None:
        while not self.stop_event.is_set():
            now = datetime.now()
            # Prune old day keys
            today_prefix = now.strftime("%Y-%m-%d")
            self.fired_keys = {k for k in self.fired_keys if k.startswith(today_prefix)}

            schedule = self.get_schedule_fn()
            for pump_key, cfg in schedule.items():
                pump_id = int(pump_key)
                pulses = compute_today_pulses(cfg, now)
                pulse_sec = float(cfg["pulse_seconds"])

                for idx, p_time in enumerate(pulses, start=1):
                    delta_sec = (now - p_time).total_seconds()
                    fire_id = f"{today_prefix}_P{pump_id}_{p_time.strftime('%H%M%S')}"
                    # Fire within a 1.5s window after scheduled pulse time
                    if 0 <= delta_sec < 1.5 and fire_id not in self.fired_keys:
                        self.fired_keys.add(fire_id)
                        self._run_pulse_async(
                            pump_id,
                            pulse_sec,
                            f"pulse {idx}/{len(pulses)} of window {cfg['start_time']}",
                        )

            self.stop_event.wait(0.25)


def print_status(schedule: dict[str, dict]) -> None:
    now = datetime.now()
    print(f"\n=== Pump Schedule (Current Time: {now.strftime('%Y-%m-%d %H:%M:%S')}) ===")
    for p in range(1, 6):
        cfg = schedule[str(p)]
        status = "ON " if cfg["enabled"] else "OFF"
        pulses = compute_today_pulses(cfg, now)
        times_str = ", ".join(dt.strftime("%H:%M:%S") for dt in pulses) if pulses else "none"
        print(
            f"Pump {p} [{status}] | Start: {cfg['start_time']} | "
            f"Window: {cfg['duration_hours']}h | Pumps: {cfg['pump_count']}x | "
            f"Pulse: {cfg['pulse_seconds']}s\n"
            f"       Today's pulse times: {times_str}"
        )
    print()


def edit_pump(schedule: dict[str, dict], lock: threading.Lock) -> None:
    raw_id = input("Select pump (1-5): ").strip()
    if raw_id not in {"1", "2", "3", "4", "5"}:
        print("Invalid pump number.")
        return

    with lock:
        cfg = dict(schedule[raw_id])

    print(f"Editing Pump {raw_id} (press Enter to keep current value):")

    en_in = input(f"Enabled (y/n) [{'y' if cfg['enabled'] else 'n'}]: ").strip().lower()
    if en_in in {"y", "yes", "true", "1"}:
        cfg["enabled"] = True
    elif en_in in {"n", "no", "false", "0"}:
        cfg["enabled"] = False

    while True:
        t_in = input(f"Start time HH:MM (24h) [{cfg['start_time']}]: ").strip()
        if not t_in:
            break
        try:
            datetime.strptime(t_in, "%H:%M")
            cfg["start_time"] = t_in
            break
        except ValueError:
            print("Use HH:MM format, e.g., 08:30 or 18:00.")

    while True:
        h_in = input(f"Active duration in hours [{cfg['duration_hours']}]: ").strip()
        if not h_in:
            break
        try:
            val = float(h_in)
            if val >= 0:
                cfg["duration_hours"] = val
                break
        except ValueError:
            pass
        print("Enter a non-negative number (e.g., 2 or 0.5).")

    while True:
        c_in = input(f"Number of times to pump in window [{cfg['pump_count']}]: ").strip()
        if not c_in:
            break
        try:
            val = int(c_in)
            if val >= 0:
                cfg["pump_count"] = val
                break
        except ValueError:
            pass
        print("Enter a non-negative integer.")

    while True:
        s_in = input(f"Seconds per pump pulse [{cfg['pulse_seconds']}]: ").strip()
        if not s_in:
            break
        try:
            val = float(s_in)
            if val > 0:
                cfg["pulse_seconds"] = val
                break
        except ValueError:
            pass
        print("Enter a positive number of seconds.")

    with lock:
        schedule[raw_id] = cfg
        save_schedule(schedule)
    print(f"Saved Pump {raw_id} settings.")


def main() -> None:
    schedule_lock = threading.Lock()
    schedule = load_schedule()

    def get_sched():
        with schedule_lock:
            return json.loads(json.dumps(schedule))

    def log_msg(msg: str):
        print(f"\n{msg}\n> ", end="", flush=True)

    hw = PumpHardware(PUMP_PINS)
    scheduler = SchedulerThread(hw, get_sched, log_msg)
    scheduler.start()

    print("5-Pump Terminal Controller started. All pumps start OFF.")
    print_status(get_sched())

    try:
        while True:
            print("Commands: [s]tatus | [e]dit pump | [t]est pulse now | [x] stop all pumps | [q]uit")
            cmd = input("> ").strip().lower()

            if cmd in {"s", "status"}:
                print_status(get_sched())
            elif cmd in {"e", "edit"}:
                edit_pump(schedule, schedule_lock)
            elif cmd in {"t", "test"}:
                p_in = input("Test which pump (1-5)? ").strip()
                if p_in in {"1", "2", "3", "4", "5"}:
                    sec_in = input("Pulse duration in seconds [2.0]: ").strip()
                    sec = float(sec_in) if sec_in else 2.0
                    pid = int(p_in)
                    print(f"Pulsing Pump {pid} for {sec}s...")
                    hw.pulse(pid, sec)
                    print("Done.")
                else:
                    print("Invalid pump.")
            elif cmd in {"x", "stop"}:
                hw.stop_all()
                print("All pumps stopped.")
            elif cmd in {"q", "quit", "exit"}:
                break
            else:
                print("Unknown command.")
    except KeyboardInterrupt:
        print("\nInterrupted.")
    finally:
        print("Shutting down scheduler and stopping all pumps...")
        scheduler.stop()
        hw.close()
        print("Clean exit.")


if __name__ == "__main__":
    main()
