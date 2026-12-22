"""Opt-in integration checks against dedicated local services."""

import sys

from graph import database, paths, sensors


def canonical(rows):
    return sorted(tuple(e["ref"] for e in p) for p in rows)


if __name__ == "__main__":
    if "--neo4j" in sys.argv:
        database(True)
        for sensor in sensors:
            assert canonical(database(sensor=sensor)) == canonical(paths(sensor)), (
                sensor
            )
        print("Neo4j path parity", len(sensors))
    if "--ollama" in sys.argv:
        from fastapi import HTTPException

        from app import Question, interpret

        failed = []
        for word, key in [
            ("lots", "schedules"),
            ("tools", "feeds"),
            ("documents", "requires"),
            ("lines", "serves"),
            ("products", "produces"),
        ]:
            try:
                answer = interpret(Question(question=f"Which {word} depend on TS-41?"))
            except HTTPException as e:
                print(word, e.detail)
                failed.append(word)
                continue
            assert answer["kind"] == key
            print(answer["answer"])
        assert not failed, failed
