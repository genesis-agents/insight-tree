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
SYNTHESIS_GRACE_DAYS = 2  # a closed week/month/quarter/year gets a report within 2 days
BINDING_DAYS = 7          # queued proposition comparisons wait at most a week
STRUCTURE_DAYS = 8        # structure is reviewed at least weekly
AUDIT_DAYS = 1            # morning/evening discovery audits: at most one missed day
COLLECTOR_HOURS = 26      # collector runs four slots a day
LEASE_HOURS = 6           # a write lease held longer is an orphan awaiting reconciliation
DERIVED_HOURS = 2         # Pages/control/derived lag behind main at most one hourly run
UPLOAD_DAYS = 3           # an agent-upload issue open longer is an unprocessed backlog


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


def check_audits(root, today):
    runs = [p.name for p in (root / "discovery" / "runs").glob("*.json") if re.search(r"-(morning|evening)\.json$", p.name)]
    if not runs:
        return False, "没有早晚班发现审计"
    last = max(date.fromisoformat(n[:10]) for n in runs)
    slots = sorted(n[11:-5] for n in runs if n.startswith(last.isoformat()))
    return (today - last).days <= AUDIT_DAYS, f"最近一次早晚班审计 {last}（{'、'.join(slots)}），距今 {(today - last).days} 天"


def _ts(x):
    return datetime.fromisoformat(x.replace("Z", "+00:00"))


def check_collector(c, now):
    if c.get("halted"):
        return False, f"采集器停机：{c.get('halt_reason')}，需核实后协调恢复"
    lease = c.get("lease")
    if lease and now - _ts(lease["started_at"]) > timedelta(hours=LEASE_HOURS):
        return False, f"采集器租约 {lease['owner']} 自 {lease['started_at'][:16]} 起未释放"
    done = [r for r in c.get("rounds", []) if r.get("outcome") in ("completed", "budget") and r.get("ended_at")]
    if not done:
        return False, "采集器没有完成过任何一轮"
    last = max(done, key=lambda r: r["ended_at"])
    age = now - _ts(last["ended_at"])
    cooled = sum(1 for v in c.get("sources", {}).values() if v.get("cooldown_until", "") > now.astimezone(TZ).date().isoformat())
    return age <= timedelta(hours=COLLECTOR_HOURS), (f"最近完成 {last['date']} {last['slot']}，{last.get('attempted')} 个站点、"
                                                    f"{last.get('candidates')} 条候选，距今 {age.total_seconds() / 3600:.0f} 小时；冷却中站点 {cooled} 个")


def check_leases(leases, now):
    stuck = []
    for lane, st in sorted(leases.items()):
        for l in ([st.get("lease")] if st.get("lease") else []) + list(st.get("leases") or []):
            if now - _ts(l["acquired_at"]) > timedelta(hours=LEASE_HOURS):
                stuck.append(f"{lane}:{l['branch']}（{l['acquired_at'][:16]}）")
    held = sum(bool(st.get("lease")) + len(st.get("leases") or []) for st in leases.values())
    return not stuck, ("超时未释放：" + "；".join(stuck)) if stuck else f"{len(leases)} 条线，当前占用 {held} 个，均未超时"


def check_derived(derived, main_sha, main_time, now):
    if derived.get("main_sha") == main_sha:
        return True, f"页面快照与 main {main_sha[:7]} 一致"
    lag = now - main_time
    return lag <= timedelta(hours=DERIVED_HOURS), f"页面快照停在 {derived.get('main_sha', '')[:7]}，main 已前进 {lag.total_seconds() / 3600:.1f} 小时"


def check_uploads(issues, now):
    """Open uploads older than UPLOAD_DAYS: held-review ones are records waiting for an
    Agent's review; unlabelled ones were never processed by the server at all."""
    old = [i for i in issues if now - _ts(i["createdAt"]) > timedelta(days=UPLOAD_DAYS)]
    held = [i for i in old if "held-review" in [l.get("name") for l in i.get("labels", [])]]
    stuck = [i for i in old if i not in held]
    if not old:
        return True, f"开放上传 {len(issues)} 个，无超过 {UPLOAD_DAYS} 天的积压"
    parts = []
    if held:parts.append(f"{len(held)} 个待审记录超过 {UPLOAD_DAYS} 天未复核：" + "、".join(f"#{i['number']}" for i in held[:10]))
    if stuck:parts.append(f"{len(stuck)} 个上传超过 {UPLOAD_DAYS} 天未处理：" + "、".join(f"#{i['number']}" for i in stuck[:10]))
    return False, "；".join(parts)


def evaluate(root, reg, state, units, now, extra=None):
    today = now.astimezone(TZ).date()
    out = [
        ("调度器运行", *check_scheduler(state, now)),
        ("证据入库", *check_evidence(reg, today)),
        ("周期报告", *check_synthesis(units, today)),
        ("命题对照", *check_bindings(reg, root, today)),
        ("结构审视", *check_structure(state, now)),
    ]
    extra = extra or {}
    if (root / "discovery" / "runs").is_dir():
        out.append(("早晚班发现审计", *check_audits(root, today)))
    if "collector" in extra:
        out.append(("信源采集器", *check_collector(extra["collector"], now)))
    if "leases" in extra:
        out.append(("写锁", *check_leases(extra["leases"], now)))
    if "derived" in extra:
        out.append(("页面同步", *check_derived(extra["derived"], extra["main_sha"], extra["main_time"], now)))
    if "uploads" in extra:
        out.append(("上传积压", *check_uploads(extra["uploads"], now)))
    return out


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
    p.add_argument("--collector", help="collector-state.json from control/source-crawl")
    p.add_argument("--derived", help="derived-state.json from control/derived")
    p.add_argument("--lease", action="append", default=[], help="lane=writer-state.json (repeatable)")
    p.add_argument("--uploads", help="open agent-upload issues as JSON [{number, createdAt}]")
    a = p.parse_args()
    root = pathlib.Path(a.root)
    sys.path[:0] = [str(root / "scripts" / "core")]
    from synthesis_cycle import plan
    reg = json.loads((root / "registry.json").read_text(encoding="utf-8"))
    state = json.loads(pathlib.Path(a.scheduler).read_text(encoding="utf-8"))
    now = datetime.fromisoformat(a.now.replace("Z", "+00:00")) if a.now else datetime.now(timezone.utc)
    base = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    reports = {p.relative_to(root).as_posix(): json.loads(p.read_text(encoding="utf-8")) for p in (root / "synthesis").glob("*.json")}
    from derived import registry_at
    def read_registry(sha):
        return registry_at(sha, root)
    units = plan(now.astimezone(TZ).date(), base, reports, reg, read_registry, state)
    extra = {}
    load = lambda f: json.loads(pathlib.Path(f).read_text(encoding="utf-8"))
    if a.collector:
        extra["collector"] = load(a.collector)
    if a.lease:
        extra["leases"] = {x.split("=", 1)[0]: load(x.split("=", 1)[1]) for x in a.lease}
    if a.uploads:
        extra["uploads"] = load(a.uploads)
    if a.derived:
        extra["derived"] = load(a.derived)
        extra["main_sha"] = base
        extra["main_time"] = datetime.fromisoformat(subprocess.run(["git", "-C", str(root), "show", "-s", "--format=%cI", "HEAD"],
                                                                   capture_output=True, text=True).stdout.strip())
    results = evaluate(root, reg, state, units, now, extra)
    bad, body = render(results, now, base)
    pathlib.Path(a.out).write_text(body, encoding="utf-8")
    print(body)
    print(f"STALLED={bad}")


if __name__ == "__main__":
    main()
