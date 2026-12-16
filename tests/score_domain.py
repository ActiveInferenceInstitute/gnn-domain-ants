"""Independently validate ant-labor trace pairs and reconstruct pilot endpoints."""

import argparse
import json
from collections import deque
from hashlib import sha256
from pathlib import Path


def encode(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n").encode()


def digest(value: object) -> str:
    return sha256(encode(value)).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def walk(
    public: list[dict], truth: list[dict], expected_workers: set[int], clock: range,
    opening: list[int], latency: int, traveling_at_open: dict[int, tuple[int, int]] | None = None,
) -> tuple[list[dict], list[int], dict[int, tuple[int, int]]]:

    require(len(public) == len(truth) == len(clock), "Incomplete timeline")
    rows = []
    traveling = dict(traveling_at_open or {})
    for observed, audit, tick in zip(public, truth, clock, strict=True):
        require(observed["tick"] == audit["tick"] == tick, "Tick order changed")
        events = {event["worker"]: event for event in observed["events"]}
        require(
            set(events) == expected_workers and len(events) == len(observed["events"]),
            "Removed, missing or duplicate worker in timeline",
        )
        require(len(audit["flow"]) == len(audit["serviced"]) == len(opening) == 2, "Invalid queues")
        completed: set[int] = set()
        next_queue = []
        additions = []
        for task, (flow, serviced) in enumerate(zip(audit["flow"], audit["serviced"], strict=True)):
            capacity = {
                identifier for identifier, event in events.items()
                if event["decision"] == {"action": "persist", "task": task}
            }
            expected_completed = min(opening[task] + flow["arrivals"], len(capacity))
            require(
                flow["opening"] == opening[task] and flow["arrivals"] >= 0
                and flow["closing"] >= 0 and flow["completed"] == expected_completed
                and flow["closing"] == flow["opening"] + flow["arrivals"] - flow["completed"],
                "Task flow fails conservation or service limit",
            )
            served = set(serviced)
            require(
                served <= capacity and not completed.intersection(served)
                and len(served) == len(serviced) == expected_completed,
                "Service attribution fails capacity or uniqueness",
            )
            completed.update(served)
            next_queue.append(flow["closing"])
            additions.append(flow["arrivals"])

        switched = 0
        inspected = 0
        for identifier, event in events.items():
            decision = event["decision"]
            view = event["pre_action"]
            action = decision["action"]
            task = decision["task"]
            require(action in {"wait", "inspect", "switch", "persist"}, "Unknown action")
            require(event["cost"] == {
                "effort": int(identifier in completed),
                "inspection": int(action == "inspect"),
                "switch_delay_ticks": latency if action == "switch" else 0,
            }, "Cost disagrees with task flow or decision")
            if identifier in traveling:
                ready, destination = traveling[identifier]
                if ready > tick:
                    require(
                        action == "wait" and view["travel_remaining"] == ready - tick,
                        "Worker acted before switch latency expired",
                    )
                else:
                    require(view["zone"] == destination and not view["travel_remaining"], "Switch failed")
                    del traveling[identifier]
            if action == "switch":
                require(task in {0, 1} and view["zone"] == 2, "Invalid switch")
                traveling[identifier] = (tick + latency, task)
                switched += 1
            elif action == "persist":
                require(view["zone"] == task and not view["travel_remaining"], "Invalid persistence")
            else:
                require(task is None, "Wait or inspect had a task target")
            if action == "inspect":
                inspected += 1
        rows.append({
            "arrivals": additions, "closing": next_queue, "completed": completed,
            "switched": switched, "inspected": inspected,
        })
        opening = next_queue
    return rows, opening, traveling


def score(public: dict, truth: dict) -> dict:
    public = {key: value for key, value in public.items() if key != "execution"}
    require(public["schema"] == "gnn-ant-labor/public-v1", "Unknown public schema")
    require(truth["schema"] == "gnn-ant-labor/evaluator-v1", "Unknown evaluator schema")
    require(truth["public_sha256"] == digest(public), "Trace pair digest does not match")
    config = truth["config"]
    workers = set(range(config["workers"]))
    cut = config["baseline_ticks"]
    followup = config["followup_ticks"]
    recovery_window = config["recovery_window_ticks"]
    latency = config["switch_latency_ticks"]
    runs = []
    baseline_arrivals = None
    followup_arrivals = None
    for observed, audit in zip(public["runs"], truth["runs"], strict=True):
        policy = observed["policy"]
        require(audit["policy"] == policy, "Policies are misaligned")
        baseline, pending, traveling = walk(
            observed["baseline"], audit["baseline"], workers, range(cut), [0, 0], latency,
        )
        matched = [row["arrivals"] for row in baseline]
        if baseline_arrivals is None:
            baseline_arrivals = matched
        require(baseline_arrivals == matched, "Baseline arrivals differ across policies")
        baseline_tasks = sum(len(row["completed"]) for row in baseline)
        recent = set().union(*(row["completed"] for row in baseline[-config["inactivity_window_ticks"]:]))
        inactive = workers - recent
        baseline_hash = digest(observed["baseline"])
        arm_names = set()
        for fork, arm in zip(observed["forks"], audit["forks"], strict=True):
            require(
                fork["fork"] == arm["fork"] and fork["baseline_sha256"] == baseline_hash,
                "Fork does not share the declared baseline",
            )
            name = arm["arm"]
            require(name in {"active", "inactive", "sham"} and name not in arm_names, "Unexpected arm")
            arm_names.add(name)
            pool = {"active": recent, "inactive": inactive, "sham": set()}[name]
            expected_count = 0 if name == "sham" else config["removal_count"]
            if len(pool) < expected_count:
                unavailable = {
                    "status": "unavailable", "reason": "insufficient_eligible_workers",
                    "eligible_workers": len(pool), "required_workers": expected_count,
                }
                require(
                    fork["terminal"] == "unavailable" and fork["ticks"] == []
                    and arm["ticks"] == [] and arm["terminal"] == unavailable
                    and set(arm) == {"fork", "arm", "ticks", "terminal"},
                    "Infeasible arm does not match baseline eligibility",
                )
                runs.append({"policy": policy, "arm": name, "baseline_tasks": baseline_tasks} | unavailable)
                continue
            require(fork["terminal"] == "horizon", "Feasible arm must reach the horizon")
            removed = set(arm["removed"])
            require(
                removed <= pool and len(arm["removed"]) == len(removed) == expected_count,
                "Wrong removal size or class",
            )
            reserve = inactive - removed
            require(set(arm["surviving_inactive"]) == reserve, "Incorrect inactive survivor cohort")
            survivors = workers - removed
            rows, closing, _ = walk(
                fork["ticks"], arm["ticks"], survivors, range(cut, cut + followup), pending, latency,
                {worker: transit for worker, transit in traveling.items() if worker in survivors},
            )
            require(
                arm["terminal"] == {"survivors": len(survivors), "pending": closing},
                "Terminal state is inconsistent",
            )
            matched = [row["arrivals"] for row in rows]
            if followup_arrivals is None:
                followup_arrivals = matched
            require(followup_arrivals == matched, "Follow-up arrivals differ across arms")
            activated = set()
            activated_at = None
            recovered_at = None
            # Compare rolling completed work with baseline mean scaled by window and fraction.
            work = deque(maxlen=recovery_window)
            for elapsed, row in enumerate(rows, 1):
                activated.update(row["completed"] & reserve)
                if activated and activated_at is None:
                    activated_at = elapsed
                work.append(len(row["completed"]))
                if (
                    recovered_at is None and baseline_tasks and len(work) == recovery_window
                    and sum(work) * cut >= baseline_tasks * len(work) * config["recovery_fraction"]
                ):
                    recovered_at = elapsed
            runs.append({
                "policy": policy, "arm": name, "survivors": len(survivors),
                "baseline_tasks": baseline_tasks, "reserve_survivors": len(reserve),
                "activated": len(activated), "first_activation_tick": activated_at,
                "recovery_tick": recovered_at, "recovery_censor_tick": followup if recovered_at is None else None,
                "switches": sum(row["switched"] for row in rows),
                "inspections": sum(row["inspected"] for row in rows),
                "tasks": sum(len(row["completed"]) for row in rows),
                "arrivals": sum(sum(row["arrivals"]) for row in rows),
                "first_ten_tasks": sum(len(row["completed"]) for row in rows[:10]),
                "backlog_task_ticks": sum(sum(row["closing"]) for row in rows),
                "final_backlog": sum(closing),
            })
        require(arm_names == {"active", "inactive", "sham"}, "Arm missing")
    require(
        sorted(observed["policy"] for observed in public["runs"]) == ["age", "inferred", "threshold"],
        "Unexpected policy set",
    )
    return {"schema": "gnn-ant-labor/score-v1", "runs": runs}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("public", type=Path)
    parser.add_argument("evaluator", type=Path)
    args = parser.parse_args()
    print(json.dumps(score(json.loads(args.public.read_bytes()), json.loads(args.evaluator.read_bytes())),
                     sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
