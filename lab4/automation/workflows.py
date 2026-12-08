"""Temporal Workflows (deterministic coordination only; all I/O is in activities).

IngestWorkflow      id = ingest-<workspace tag>-<batch_id> (batch id = hash of the files' contents): started by the
                    detector; a duplicate event for the same batch is rejected by Temporal.
TopicReportWorkflow started by the Schedule; its workflow id (schedule id + scheduled time) is the
                    stable run id: a retried activity or a replayed workflow publishes the same report.
"""
from __future__ import annotations

from datetime import timedelta

from temporalio import workflow
from temporalio.common import RetryPolicy
from temporalio.exceptions import ActivityError, ApplicationError

with workflow.unsafe.imports_passed_through():
    from .activities import (freeze_scope, ingest_batch, publish_report, record_batch, run_topic_agent,
                             verify_batch)

AGENT_RETRY = RetryPolicy(initial_interval=timedelta(seconds=5), backoff_coefficient=2.0,
                          maximum_interval=timedelta(minutes=1), maximum_attempts=3)
IO_RETRY = RetryPolicy(initial_interval=timedelta(seconds=2), backoff_coefficient=2.0,
                       maximum_interval=timedelta(seconds=30), maximum_attempts=5)


@workflow.defn
class IngestWorkflow:
    @workflow.run
    async def run(self, batch_id: str) -> dict:
        try:
            agent = await workflow.execute_activity(
                ingest_batch, batch_id, start_to_close_timeout=timedelta(hours=2),
                heartbeat_timeout=timedelta(seconds=60), retry_policy=AGENT_RETRY)
        except ActivityError as exc:
            agent = {"status": "failed", "task_id": None, "runs": 0, "llm_calls": 0,
                     "error": str(exc.cause or exc)[:300]}
        check = await workflow.execute_activity(verify_batch, batch_id, start_to_close_timeout=timedelta(minutes=5),
                                                retry_policy=IO_RETRY)
        status = "indexed" if check["complete"] else ("partial" if agent["status"] != "completed" else "incomplete")
        result = {"agent": agent, "check": check, "workflow_id": workflow.info().workflow_id,
                  "run_id": workflow.info().run_id}
        await workflow.execute_activity(record_batch, args=[batch_id, status, result],
                                        start_to_close_timeout=timedelta(minutes=1), retry_policy=IO_RETRY)
        if status != "indexed":
            # an incomplete batch fails its workflow, so a replayed event / detector restart can start it
            # again (id reuse policy ALLOW_DUPLICATE_FAILED_ONLY); status and partial result are recorded.
            raise ApplicationError(f"batch {batch_id} not fully ingested ({status})", non_retryable=True)
        return {"batch_id": batch_id, "status": status, "documents": check["documents"],
                "harness_task": agent["task_id"], "harness_runs": agent["runs"], "llm_calls": agent["llm_calls"]}


@workflow.defn
class TopicReportWorkflow:
    @workflow.run
    async def run(self) -> dict:
        info = workflow.info()
        run_id = info.workflow_id                       # schedule id + scheduled time: stable per period
        scheduled = workflow.now().replace(microsecond=0).isoformat()   # workflow time: replay-safe
        task_id = "topics-" + "".join(ch for ch in run_id if ch.isalnum() or ch == "-")[-40:]
        run = {"run_id": run_id, "workflow_id": info.workflow_id, "task_id": task_id, "scheduled_at": scheduled}
        scope = await workflow.execute_activity(freeze_scope, run, start_to_close_timeout=timedelta(minutes=5),
                                                retry_policy=IO_RETRY)
        run["frozen_at"] = scope["frozen_at"]
        try:
            agent = await workflow.execute_activity(
                run_topic_agent, run, start_to_close_timeout=timedelta(hours=1),
                heartbeat_timeout=timedelta(seconds=60), retry_policy=AGENT_RETRY)
        except ActivityError as exc:
            # retries exhausted: still publish what exists, labelled PARTIAL (never 'complete')
            agent = {"status": "failed", "error": str(exc.cause or exc)[:300]}
        pub = await workflow.execute_activity(publish_report, run, start_to_close_timeout=timedelta(minutes=10),
                                              retry_policy=IO_RETRY)
        return {"run_id": run_id, "report": pub["path"], "document_id": pub["document_id"], "status": pub["status"],
                "topics": pub["topics"], "scope_documents": scope["documents"], "harness_task": task_id,
                "agent": agent, "publish_attempt": pub["attempt"]}
