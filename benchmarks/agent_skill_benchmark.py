"""Benchmark for 100-Agent Registry and 500-Skill Discovery."""

import time
from agents.runtime import get_agent_registry
from skills.engine import get_skill_engine


def main() -> None:
    t0 = time.perf_counter()
    agents = get_agent_registry().list_all()
    t1 = time.perf_counter()
    skills = get_skill_engine().list_skills()
    t2 = time.perf_counter()
    print(f"Loaded {len(agents)} agents in {(t1 - t0)*1000:.2f} ms")
    print(f"Discovered {len(skills)} skills in {(t2 - t1)*1000:.2f} ms")


if __name__ == "__main__":
    main()
