import csv
import itertools
import os
import subprocess
import sys
import threading
import time
from contextlib import contextmanager
from pathlib import Path

# --- Messszenarien nach Tabelle 3.6: Kuerzel -> (Objektgroesse in Byte, Anzahl)
SCENARIOS = {
    "K": (4096, 400),
    "M": (1048576, 400),
    "G": (8388608, 50),
    "Z": (16777216, 25),
}

# --- Zeitliche Parameter, fuer alle Systeme gleich (Anforderung A4)
READY_TIMEOUT = 120     # Obergrenze der Bereitschaftspruefung
SETTLE_TIME = 30        # Beruhigung nach dem Start
IDLE_DURATION = 15      # Dauer der Abtastung im Ruhezustand
SAMPLE_INTERVAL = 2     # Abstand zwischen zwei Abtastungen

# --- Ablage der Ergebnisse
RESULTS = Path("measurements")
SUMMARY = RESULTS / "measurements.csv"
STATS = RESULTS / "resources.csv"
RAW = RESULTS / "_raw.csv"

SUMMARY_COLUMNS = ["SYSTEM", "SCENARIO", "MODE", "RUN"]
STATS_COLUMNS = ["SYSTEM", "SCENARIO", "MODE", "RUN",
                 "STATE", "TIMESTAMP", "CONTAINER", "MEMORY", "CPU"]

FRAMES = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"

ALL_SYSTEMS = ["minio", "rustfs", "seaweedfs", "ceph", "garage"]


# ---------------------------------------------------------------- Darstellung

@contextmanager
def spinner(text):
    """Zeigt waehrend eines Arbeitsschritts einen Kreisel, danach einen Haken."""
    stop = threading.Event()

    def spin():
        for frame in itertools.cycle(FRAMES):
            if stop.is_set():
                break
            print(f"\r  {frame} {text}", end="", flush=True)
            time.sleep(0.08)

    thread = threading.Thread(target=spin, daemon=True)
    thread.start()
    try:
        yield
    finally:
        stop.set()
        thread.join()
        print(f"\r  ✔ {text}", flush=True)


# ------------------------------------------------------------------- Steuerung

def compose(system, *args):
    subprocess.run(
        ["docker", "compose", "-f", f"compose.{system}.yaml", *args],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def client(system, *args, **kwargs):
    return subprocess.run(
        ["docker", "compose", "-f", f"compose.{system}.yaml",
         "run", "--rm", "benchmark-client", *args],
        **kwargs,
    )


def wait_ready(system):
    """Wartet, bis der S3-Endpunkt antwortet. Verfahren fuer alle Systeme gleich."""
    deadline = time.time() + READY_TIMEOUT
    while time.time() < deadline:
        result = client(system, "s3cmd", "ls",
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if result.returncode == 0:
            return
    raise RuntimeError(f"Endpunkt nach {READY_TIMEOUT} s nicht erreichbar")


# ---------------------------------------------------------------- Ressourcen

def sample_once():
    """Liest Speicher- und Prozessorwerte aller Container mit dem Label role=storage."""
    ids = subprocess.run(
        ["docker", "ps", "--filter", "label=role=storage", "--format", "{{.ID}}"],
        capture_output=True, text=True,
    )
    container_ids = ids.stdout.split()
    if not container_ids:
        return []

    result = subprocess.run(
        ["docker", "stats", "--no-stream", "--format",
         "{{.Name}};{{.MemUsage}};{{.CPUPerc}}", *container_ids],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        return []

    return [line.split(";") for line in result.stdout.strip().splitlines() if line]


@contextmanager
def sampling(system, scenario, mode, run, state):
    """Tastet den Ressourcenverbrauch ab, solange der Block laeuft."""
    stop = threading.Event()
    rows = []

    def loop():
        next_time = time.time()
        while not stop.is_set():
            timestamp = time.time()
            for name, memory, cpu in sample_once():
                rows.append([system, scenario, mode, run,
                             state, f"{timestamp:.0f}", name, memory, cpu])
            next_time += SAMPLE_INTERVAL
            wait = next_time - time.time()
            if wait > 0:
                stop.wait(wait)

    thread = threading.Thread(target=loop, daemon=True)
    thread.start()
    try:
        yield
    finally:
        stop.set()
        thread.join()
        append_rows(STATS, STATS_COLUMNS, rows)


# ---------------------------------------------------------------- Ergebnisse

def append_rows(path, columns, rows):
    """Haengt Zeilen an eine CSV an und schreibt bei Bedarf die Kopfzeile."""
    write_header = not path.exists()
    with open(path, "a", newline="") as f:
        writer = csv.writer(f)
        if write_header:
            writer.writerow(columns)
        writer.writerows(rows)


def append_result(system, scenario, mode, run):
    """Uebernimmt die Messwerte von ossperf und ergaenzt sie um System und Szenario."""
    lines = RAW.read_text().strip().splitlines()
    header = lines[0].split()
    values = lines[-1].split()

    append_rows(SUMMARY, SUMMARY_COLUMNS + header,
                [[system, scenario, mode, run] + values])
    RAW.unlink()


# ------------------------------------------------------------------- Messlauf

def measure(system, scenario, mode, run, index, total):
    """Fuehrt einen vollstaendigen Messlauf aus: Start, Ruhe, Last, Rueckbau."""
    size, count = SCENARIOS[scenario]
    label = f"{scenario}_{mode}_{run:02d}"
    start = time.time()

    command = f"ossperf.sh -n {count} -s {size} -o"
    if mode == "par":
        command += " -p"
    command += f" && cp results.csv /{RAW}"

    if run == 0:
        print(f"[Vorlauf] {scenario}_{mode}")
    else:
        print(f"[{index}/{total}] {label}")

    try:
        with spinner("System starten"):
            compose(system, "up", "-d")
            wait_ready(system)

        with spinner(f"Beruhigung ({SETTLE_TIME} s)"):
            time.sleep(SETTLE_TIME)

        with spinner(f"Ruhezustand messen ({IDLE_DURATION} s)"):
            with sampling(system, scenario, mode, run, "idle"):
                time.sleep(IDLE_DURATION)

        with spinner(f"Messung ({count} Objekte à {size} Byte)"):
            with sampling(system, scenario, mode, run, "load"):
                with open(RESULTS / f"{label}.log", "w") as log:
                    client(system, "bash", "-c", command,
                           stdout=log, stderr=subprocess.STDOUT, check=True)
            append_result(system, scenario, mode, run)
    finally:
        with spinner("System abbauen"):
            compose(system, "down", "-v")

    print(f"  {time.time() - start:.1f}s\n")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Aufruf: run.py <system|all> [wiederholungen]")

    argument = sys.argv[1]
    repetitions = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    scenarios = os.environ.get("SCENARIOS", "K M G Z").split()
    modes = os.environ.get("MODES", "seq par").split()

    if argument == "all":
        systems = ALL_SYSTEMS
    else:
        systems = [argument]

    RESULTS.mkdir(exist_ok=True)

    total = len(systems) * len(scenarios) * len(modes) * repetitions
    index = 0

    for system in systems:
        if not Path(f"compose.{system}.yaml").exists():
            raise SystemExit(f"compose.{system}.yaml nicht vorhanden")
        
        print(f"=== {system} ===")
        measure(system, "K", "seq", 0, 0, total)

        for scenario in scenarios:
            for mode in modes:
                for run in range(1, repetitions + 1):
                    index += 1
                    measure(system, scenario, mode, run, index, total)


if __name__ == "__main__":
    main()