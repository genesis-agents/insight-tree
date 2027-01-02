"""Growth health check: is every growth dimension still moving?

Read-only. Computes one verdict per dimension from the latest main and the
scheduler ledger, so a stalled engine is reported the same day instead of being
discovered by a person. It never writes research data, never takes the write
lease and never triggers an Agent; the workflow only opens/updates/closes one
alert issue.
"""
import argparse, json, pathlib, re, subprocess, sys
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

TZ = ZoneInfo("America/Toronto")
SCHEDULER_HOURS = 24      # one missed day of all four slots is a stall
EVIDENCE_DAYS = 2         # star-digest runs twice a day
SYNTHESIS_GRACE_DAYS = 2  # a closed week/month/quarter gets a report within 2 days
BINDING_DAYS = 7          # queued proposition comparisons wait at most a week
STRUCTURE_DAYS = 8        # structure is reviewed at least weekly


def slot_time(slot):
    return datetime.fromisoformat(slot).replace(tzinfo=TZ)


def check_scheduler(state, now):
    rounds = [r for r in state.get("rounds", []) if r.get("slot")]
    if state.get("halted"):
        return False, f"调度已暂停：{state.get('halt_reason')}"
    if state.get("cooldown_until") and datetime.fromisoformat(state["cooldown_until"].replace("Z", "+00:00")) > now:
        return False, f"429 冷却中，至 {state['cooldown_until']}"
    if not rounds:
        return False, "调度台账没有任何运行记录"
    last = max(rounds, key=lambda r: slot_time(r["slot"]))
    age = now - slot_time(last["slot"])
    detail = f"最近一轮 {last['slot']}（{last.get('role')}，{last.get('outcome')}），距今 {age.total_seconds() / 3600:.0f} 小时"
    return age <= timedelta(hours=SCHEDULER_HOURS), detail


def check_evidence(reg, today):
    days = [n.get("checked_date") for n in reg["nodes"] if n.get("kind") == "evidence" and n.get("checked_date")]
    if not days:
        return False, "没有任何已核实证据"
    last = max(date.fromisoformat(d) for d in days)
    return (today - last).days <= EVIDENCE_DAYS, f"最近一条证据核实于 {last}，距今 {(today - last).days} 天"


def check_synthesis(units, today):
    late = [u for u in units if u["action"] == "initial"
            and date.fromisoformat(u["period_end"]) + timedelta(days=SYNTHESIS_GRACE_DAYS) < today]
    if not late:
        return True, "已结束的周期都有报告（或仍在 2 天宽限内）"
    names = "、".join(f"{u['cadence']} {u['period_end']}" for u in late)
    return False, f"{len(late)} 份已结束周期的报告超期未出：{names}"


def check_bindings(reg, root, today):
    queue = reg.get("trends", {}).get("binding_queue", [])
    if not queue:
        return True, "命题对照队列为空"
    files = [p.name[:10] for p in (root / "trends" / "bindings").glob("*.json") if re.match(r"\d{4}-\d{2}-\d{2}-", p.name)]
    last = max((date.fromisoformat(d) for d in files), default=None)
    if last and (today - last).days <= BINDING_DAYS:
        return True, f"队列 {len(queue)} 项，最近一次对照 {last}"
    return False, f"队列 {len(queue)} 项待对照，最近一次对照 {last or '从未'}，超过 {BINDING_DAYS} 天"


def check_structure(state, now):
    rounds = [r for r in state.get("rounds", []) if r.get("role") == "structure" and r.get("slot")]
    if not rounds:
        return False, "调度器从未执行过结构审视"
    last = max(slot_time(r["slot"]) for r in rounds)
    age = (now - last).days
    return age <= STRUCTURE_DAYS, f"最近一次结构审视 {last:%Y-%m-%d}，距今 {age} 天"


def evaluate(root, reg, state, units, now):
    today = now.astimezone(TZ).date()
    return [
        ("调度器运行", *check_scheduler(state, now)),
        ("证据入库", *check_evidence(reg, today)),
        ("周期报告", *check_synthesis(units, today)),
        ("命题对照", *check_bindings(reg, root, today)),
        ("结构审视", *check_structure(state, now)),
    ]


def render(results, now, base):
    bad = [r for r in results if not r[1]]
    lines = [f"巡检时间 {now.astimezone(TZ):%Y-%m-%d %H:%M}（多伦多），main `{base[:7]}`。", ""]
    lines.append("| 维度 | 状态 | 说明 |")
    lines.append("|---|---|---|")
    for name, ok, detail in results:
        lines.append(f"| {name} | {'正常' if ok else '停滞'} | {detail} |")
    lines += ["", "本 Issue 由 growth-health 工作流自动维护：有维度停滞时打开并更新，全部恢复后自动关闭。它只报告状态，不触发任何 Agent，也不写入研究数据。"]
    return len(bad), "\n".join(lines)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", default=".")
    p.add_argument("--scheduler", required=True, help="scheduler-state.json from control/insight-scheduler")
    p.add_argument("--out", required=True)
    p.add_argument("--now", help="ISO UTC time (tests)")
    a = p.parse_args()
    root = pathlib.Path(a.root)
    sys.path[:0] = [str(root / "scripts" / "core")]
    from synthesis_cycle import plan
    reg = json.loads((root / "registry.json").read_text(encoding="utf-8"))
    state = json.loads(pathlib.Path(a.scheduler).read_text(encoding="utf-8"))
    now = datetime.fromisoformat(a.now.replace("Z", "+00:00")) if a.now else datetime.now(timezone.utc)
    base = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    reports = {p.relative_to(root).as_posix(): json.loads(p.read_text(encoding="utf-8")) for p in (root / "synthesis").glob("*.json")}
    def read_registry(sha):
        out = subprocess.run(["git", "-C", str(root), "show", f"{sha}:registry.json"], capture_output=True, text=True, encoding="utf-8")
        return json.loads(out.stdout)
    units = plan(now.astimezone(TZ).date(), base, reports, reg, read_registry, state)
    results = evaluate(root, reg, state, units, now)
    bad, body = render(results, now, base)
    pathlib.Path(a.out).write_text(body, encoding="utf-8")
    print(body)
    print(f"STALLED={bad}")


if __name__ == "__main__":
    main()
