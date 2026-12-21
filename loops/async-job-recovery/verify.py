"""Run the async recovery fixture with synthetic responses."""

PENDING = {"created", "submitting", "processing", "storing", "submission_unknown"}
TERMINAL = {"succeeded", "partial_failed", "failed"}


def recover(job_id, query, max_checks):
    for _ in range(max_checks):
        status, job = query(job_id)
        if status in {429, 500, 502, 503, 504}:
            continue
        if status != 200:
            return "lookup_failed", []
        if job["id"] != job_id:
            raise ValueError("The lookup returned a different job ID")
        if job["state"] in TERMINAL:
            return job["state"], (job.get("response") or {}).get("data", [])
        if job["state"] not in PENDING:
            raise ValueError(f"Unexpected state: {job['state']!r}")
    return "check_budget_exhausted", []


def run_fixture(replies, max_checks):
    job_id = "fixture-job-01"
    queried = []
    responses = iter(replies)

    def query(saved_id):
        queried.append(saved_id)
        return next(responses)

    result = recover(job_id, query, max_checks)
    assert queried == [job_id] * len(queried)
    return result, len(queried)


if __name__ == "__main__":
    pending = (200, {"id": "fixture-job-01", "state": "processing"})
    partial = (200, {"id": "fixture-job-01", "state": "partial_failed", "response": {"data": [{"id": "track-01"}]}})
    failed = (200, {"id": "fixture-job-01", "state": "failed"})
    unavailable = (429, {})
    assert run_fixture([unavailable, pending, partial], 4) == (("partial_failed", [{"id": "track-01"}]), 3)
    assert run_fixture([failed], 4) == (("failed", []), 1)
    assert run_fixture([(403, {})], 4) == (("lookup_failed", []), 1)
    assert run_fixture([pending, pending], 2) == (("check_budget_exhausted", []), 2)
    try:
        run_fixture([(200, {"id": "other-job", "state": "succeeded"})], 1)
    except ValueError:
        pass
    else:
        raise AssertionError("A reply for a different job passed validation")
    print("Five offline scenarios passed.")
