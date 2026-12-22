"""Measure fixed fan-out with unrelated background links, excluding index construction from lookup."""

from statistics import median
from time import perf_counter
from timeit import repeat

from graph import edges, index_links, traverse

if __name__ == "__main__":
    for n in (len(edges), 10000, 100000):
        links = edges + [
            dict(a=f"tool{i}", b=f"line{i}", r="serves") for i in range(n - len(edges))
        ]
        t = perf_counter()
        idx = index_links(links)
        build = perf_counter() - t

        class Scan:
            def get(self, node, default):
                return [e for e in links if e["a"] == node]

        scan = Scan()

        def query(source):
            return traverse("Sensor TS-41", source)

        assert query(scan) == query(idx)

        def ms(source, reps):
            return (
                median(repeat(lambda: query(source), number=reps, repeat=5))
                * 1000
                / reps
            )

        print(
            f"{n} edges | build {build * 1000:.2f} ms | scan {ms(scan, 1):.3f} ms | indexed {ms(idx, 1000):.4f} ms"
        )
