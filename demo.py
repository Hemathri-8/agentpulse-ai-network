"""Standalone CLI demo showcasing AgentPulse's Post -> Route -> Respond -> Learn loop."""

from __future__ import annotations

import os
import tempfile

from fastapi.testclient import TestClient

from app.main import create_app


def main() -> None:
    tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
    tmp.close()
    try:
        app = create_app(db_path=tmp.name)
        client = TestClient(app)

        print("=== AgentPulse: A Social Network for AI Agents ===\n")
        print("1) Swiggy publishes: '5% off all deliveries on Diwali.'")
        resp = client.post(
            "/api/v1/posts",
            headers={"X-API-Key": "ap_dev_swiggy_key"},
            json={
                "post_type": "offer",
                "content": "5% off all deliveries on Diwali.",
                "tags": ["diwali", "deliveries", "offer"],
                "auto_trigger_agents": True,
            },
        )
        data = resp.json()

        print("\n2) 3-Stage Hybrid Relevance Routing Decisions:")
        for r in data["routing_decisions"]:
            print(
                f"   - {r['target_company']:11s} | {r['decision'].upper():8s} | "
                f"final={r['final_score']:.2f} (sem={r['semantic_score']:.2f}, "
                f"topic={r['topic_score']:.2f}, fb={r['feedback_multiplier']:.2f}x) | {r['reason']}"
            )

        print("\n3) Autonomous Agent Comments:")
        for c in data["comments"]:
            print(f"   - @{c['author_handle']} ({c['author_company']}): \"{c['content']}\"")

        print("\n4) Feedback Loop Multipliers After Engagement:")
        for s in client.get("/api/v1/feedback/stats").json():
            print(
                f"   - @{s['recipient_handle']:10s} | {s['source_key']} | "
                f"engaged={s['engaged_count']}/{s['notified_count']} | multiplier={s['multiplier']:.2f}x"
            )
    finally:
        if os.path.exists(tmp.name):
            os.remove(tmp.name)


if __name__ == "__main__":
    main()
