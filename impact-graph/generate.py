"""Generate repeatable synthetic production cells with shared equipment."""

from pathlib import Path
import random

folder = Path(__file__).parent / "data"
rng = random.Random(652)
rows = (folder / "base.txt").read_text().splitlines()


def add(sentence):
    rows.append(f"SIM-{len(rows) + 1:03}|{sentence}.")


machines = ["Etcher", "Stepper", "Coater", "Polisher", "Bonder", "Furnace"]
for i in range(1, 25):
    a, b = rng.sample(machines, 2)
    a += f" A{i}"
    b += f" B{i}"
    for j, key in enumerate(["VT", "CT", "TT"]):
        sensor = f"Sensor {key}-{100 + i}"
        for machine in [[a], [b], [a, b]][j]:
            add(f"{sensor} feeds {machine}")
        add(f"{sensor} requires Check {key}-{i}")
    add(f"{a} serves Line A{i}")
    add(f"{b} serves Line B{i}")
    if i % 2:
        add(f"{b} serves Line A{i}")
    add(f"{a} requires Setup SOP-{i}")
    add(f"{b} requires Setup SOP-{i if i % 3 else i + 24}")
    add(f"Line A{i} produces Gyroscope S{i}")
    add(f"Line B{i} produces Accelerometer G{i}")
    if i % 4:
        add(f"Line A{i} produces Pressure-die F{i}")
# Assign each scheduled lot a product family. Keep original order references.
for index, row in enumerate(rows.copy()):
    if " produces " in row:
        source, product = row.split(" produces ")
        lot = f"Lot W-{index + 1001}"
        rows[index] = source + " schedules " + lot + "."
        add(f"{lot} produces {product[:-1]}")
(folder / "records.txt").write_text("\n".join(rows) + "\n")
