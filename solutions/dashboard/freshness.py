from pipeline.warehouse import connect


def freshness() -> tuple[str, str]:
    with connect(read_only=True) as con:
        runs = con.execute("select run_day, status from ops.pipeline_runs order by started_at desc").fetchall()
    loaded = [day for day, status in runs if status == "success"]
    if not loaded:
        return "error", "No successful run yet"
    through = f"Data through {max(loaded)}"
    last_day, last_status = runs[0]
    if last_status == "success":
        return "ok", through
    return "warning", f"{through}. The last run, for {last_day}, did not finish"
