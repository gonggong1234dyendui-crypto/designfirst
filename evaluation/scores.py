"""Compute paired, nested descriptive summaries; retain a per-row audit trail."""
from collections import Counter, defaultdict
from statistics import mean

from bench import (DEVICES, PAIR_SHEET, SCORES, SHEET, load_plan, new_folder,
                   number, pair_ids, read_csv, receipts, require, write_csv, write_json)


def average(values):
    values = list(values)
    return mean(values) if values else None


def grade(value):
    require(value in {"", "1", "2", "3", "4", "5"}, f"invalid rating {value!r}")
    return int(value) if value else None


def tally_outcomes(rows):
    return {
        "task_outcome": dict(Counter(r["task_outcome"] or "missing" for r in rows)),
        "access_barrier": dict(Counter(r["access_barrier"] or "missing" for r in rows)),
        "impression_votes": dict(Counter(r["human_impression"] or "missing" for r in rows)),
        "confidence_counts": dict(Counter(r["confidence"] or "missing" for r in rows)),
    }


def join_ratings(judges, data, ledger):
    raw = []
    pair_raw = []
    expected_pairs = set(pair_ids(data))
    for judge in data["config"]["judges"]:
        rows = read_csv(judges / judge / "scores.csv", SHEET)
        keys = {(r["id"], r["device"]) for r in rows}
        required = {(i, d) for i in ledger for d in DEVICES}
        require(len(keys) == len(rows) and keys <= required, "duplicate or unknown rating")
        # A returned sheet can omit whole observations. Keep them explicit in the joined table.
        for i, device in sorted(required - keys):
            rows.append(dict.fromkeys(SHEET, "") | dict(id=i, judge=judge, device=device,
                                                        missing_reason="row not returned"))
        for row in rows:
            require(row["judge"] == judge, "judge mismatch")
            entry = ledger[row["id"]]
            levels = [grade(row[k]) for k in SCORES]
            impression = row["human_impression"]
            if impression != "unsure":
                grade(impression)
            grade(row["confidence"])
            require(bool(impression) == bool(row["confidence"]), "confidence required for impression vote")
            require(row["task_outcome"] in {"", "unknown", "complete", "incomplete"} and
                    row["access_barrier"] in {"", "unknown", "blocking", "none_observed"},
                    "invalid behavior or accessibility observation")
            require(entry["status"] == "ready" or
                    not any(levels) and not impression and row["task_outcome"] in ("", "unknown")
                    and row["access_barrier"] in ("", "unknown"), "unavailable output was scored")
            if None in levels or not impression or row["task_outcome"] in ("", "unknown") or row["access_barrier"] in ("", "unknown"):
                require(row["missing_reason"].strip(), "give a reason for missing evidence")
            if any(levels[:3]) or impression:
                require(row["visual_evidence"].strip(), "visual ratings need a visual observation")
            if row["task_outcome"] in ("complete", "incomplete"):
                require(row["interaction_evidence"].strip(), "task trial needs an action and observed result")
            if row["access_barrier"] in ("blocking", "none_observed"):
                require(row["access_evidence"].strip(), "accessibility conclusion needs a scoped observation")
            if row["interaction"]:
                require(row["task_outcome"] in ("complete", "incomplete"), "interaction rating needs a task trial")
            quality = average(levels) if all(x is not None for x in levels) else None
            raw.append(dict(row, task=entry["task"], batch=entry["batch"], arm=entry["arm"],
                            delivery=entry["status"], quality=quality,
                            lower_quality=1 if entry["status"] == "failed" else quality))
        pairs = read_csv(judges / judge / "structures.csv", PAIR_SHEET)
        seen = set()
        for row in pairs:
            key = tuple(sorted([row["first"], row["second"]]))
            require(row["judge"] == judge and key in expected_pairs and key not in seen,
                    "invalid structure pair")
            seen.add(key)
            l, r = [ledger[i] for i in key]
            require(row["verdict"] in {"", "avoidable", "necessary", "brand", "distinct", "unknown"},
                    "invalid structure verdict")
            if row["verdict"] in ("", "unknown"):
                require(row["missing_reason"].strip(), "give a reason for missing comparison")
            else:
                require(l["status"] == r["status"] == "ready" and row["observation"].strip(),
                        "structure comparison needs two observed outputs and an observation")
            pair_raw.append(dict(row, arm=l["arm"], first_task=ledger[row["first"]]["task"],
                                 second_task=ledger[row["second"]]["task"],
                                 kind="within_task" if l["task"] == r["task"] else "across_products"))
        for a, b in sorted(expected_pairs - seen):
            l, r = ledger[a], ledger[b]
            pair_raw.append(dict(first=a, second=b, judge=judge, arm=l["arm"],
                                 first_task=l["task"], second_task=r["task"],
                                 kind="within_task" if l["task"] == r["task"] else "across_products",
                                 verdict="", observation="", missing_reason="row not returned"))
    return raw, pair_raw


def comparison(rows, other, metric):
    observations = {(r["task"], r["batch"], r["judge"], r["device"], r["arm"]): r for r in rows}
    paired = []
    groups = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for unique, r in observations.items():
        task, batch, judge, device, arm = unique
        if arm != "C":
            continue
        ref = observations[task, batch, judge, device, other]
        delta = None if r[metric] is None or ref[metric] is None else r[metric] - ref[metric]
        paired.append(dict(task=task, batch=batch, judge=judge, device=device, metric=metric, reference=other,
                           candidate_id=r["id"], reference_id=ref["id"], candidate_value=r[metric],
                           reference_value=ref[metric], delta=delta))
        if delta is not None:
            groups[task][batch][judge].append(delta)
    tasks = sorted({r["task"] for r in rows})
    task_means, batch_means = {}, {}
    for task in tasks:
        batches = {}
        for batch in sorted({r["batch"] for r in rows if r["task"] == task}):
            by_judge = groups[task][batch]
            batches[batch] = average(mean(vals) for vals in by_judge.values())
        batch_means[task] = batches
        task_means[task] = average(v for v in batches.values() if v is not None)
    # Complete-task result needs at least one matched observation per task.
    complete = all(v is not None for v in task_means.values())
    observed = [v for v in task_means.values() if v is not None]
    dropped = {}
    for task in tasks:
        kept = [v for t, v in task_means.items() if t != task]
        dropped[task] = average(kept) if None not in kept else None
    observed_batches = [v for batch in batch_means.values() for v in batch.values() if v is not None]
    return paired, dict(by_task=task_means, by_task_batch=batch_means, equal_task_mean=average(observed) if complete else None,
                        observed_tasks_mean=average(observed), leave_one_task_out=dropped,
                        matched_device_rows=sum(r["delta"] is not None for r in paired),
                        planned_device_rows=len(paired), tied_task_batches=sum(v == 0 for v in observed_batches),
                        observed_task_batches=len(observed_batches))


def summarize(folder, judges, out):
    data = load_plan(folder)
    ledger = receipts(folder, data)
    synthetic = data["synthetic"]
    require((judges / "SYNTHETIC.txt").is_file() == synthetic, "synthetic provenance mismatch")
    require(not out.resolve().is_relative_to(judges.resolve()), "judge materials cannot contain a decoded report")
    raw, structures = join_ratings(judges, data, ledger)
    synthetic_purpose = ("合成测试数据，仅验证管道" if data["config"]["designfirst"] == "0.1.0"
                         else "Synthetic test data for pipeline testing only.")
    results = {"purpose": synthetic_purpose if synthetic else "observations",
               "phase": data["phase"], "environment": data["config"]["environment"],
               "cost_and_delivery": {}, "outcomes_by_arm": {}, "structure": {}, "comparisons": {}}
    for arm in "ABC":
        entries = [e for e in ledger.values() if e["arm"] == arm]
        dlimit = data["config"]["draft_minutes"]
        rlimit = data["config"]["revision_minutes"]
        late = [e["id"] for e in entries if number(e["draft_minutes"]) > dlimit or number(e["revision_minutes"]) > rlimit]
        totals = {}
        for stage in ("draft", "revision"):
            tokens = [e[stage+"_tokens"] for e in entries]
            totals[stage+"_minutes"] = sum(number(e[stage+"_minutes"]) for e in entries)
            totals[stage+"_tokens_known_sum"] = sum(int(v) for v in tokens if v != "unavailable")
            totals[stage+"_tokens_unavailable"] = tokens.count("unavailable")
        results["cost_and_delivery"][arm] = dict(totals, status_counts=dict(Counter(e["status"] for e in entries)),
                                                  over_budget_ids=late)
        own = [r for r in raw if r["arm"] == arm]
        results["outcomes_by_arm"][arm] = {d: tally_outcomes([r for r in own if r["device"] == d]) for d in DEVICES}
        for kind in ("within_task", "across_products"):
            subset = [r for r in structures if r["arm"] == arm and r["kind"] == kind]
            counts = Counter(r["verdict"] or "missing" for r in subset)
            eligible = counts["avoidable"] + counts["distinct"]
            results["structure"][arm + "_" + kind] = dict(counts=dict(counts), eligible_votes=eligible,
                avoidable_fraction=counts["avoidable"]/eligible if eligible else None)
    audit = []
    for other in "AB":
        for metric in ("quality", "lower_quality"):
            rows, summary = comparison(raw, other, metric)
            results["comparisons"]["C-" + other + "_" + metric] = summary
            audit.extend(rows)
    with new_folder(out) as target:
        write_json(target / ("SYNTHETIC-summary.json" if synthetic else "summary.json"), results)
        write_csv(target / "ratings-joined.csv", [*SHEET, "task", "batch", "arm", "delivery", "quality", "lower_quality"], raw)
        write_csv(target / "comparisons.csv", list(audit[0]), audit)
        write_csv(target / "structure-joined.csv", [*PAIR_SHEET, "arm", "first_task", "second_task", "kind"], structures)
    return results
