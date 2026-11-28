"""Data Engineering for AI lab: hardening agentic retrieval and context engineering.

Run it:  python lab_agent_retrieval.py
It shows the three failures of the naive retriever, then runs the eval suite. Implement the three
functions marked TODO (Exercises 1 to 3) until every eval passes. Standard library only.
"""
from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass, field
from typing import Any, Dict, List

# --- 1. SIMULATED ENTERPRISE DATA SOURCES ---------------------------------------------------------

# Mock embedding: a deterministic bag of keywords over five dimensions.
DIMENSIONS = ["compliance", "refund", "incident", "latency", "auth"]
KEYWORDS = {
    "compliance": ["policy", "compliance", "approval", "rule", "audit"],
    "refund": ["refund", "return", "chargeback", "window"],
    "incident": ["incident", "inc-", "outage", "sev", "postmortem", "root cause"],
    "latency": ["latency", "timeout", "slow", "pool", "connection", "circuit"],
    "auth": ["auth", "oauth", "token", "key", "signing", "credential", "security"],
}


CODE_PATTERN = re.compile(r"\b[A-Z]{2,}-[A-Z0-9-]+\b")   # ERR-4092, INC-8841, ERR-POOL-TIMEOUT


def mock_embed(text: str) -> List[float]:
    """Counts keyword hits per dimension and normalises. Like a real embedding model, it cannot
    see exact identifiers: error codes and ticket ids are dropped before counting."""
    t = CODE_PATTERN.sub(" ", text).lower()
    raw = [float(sum(t.count(k) for k in KEYWORDS[d])) for d in DIMENSIONS]
    norm = math.sqrt(sum(v * v for v in raw)) or 1.0
    return [v / norm for v in raw]


def embed_query(text: str) -> List[float]:
    return mock_embed(text)


@dataclass
class DocumentChunk:
    chunk_id: str
    title: str
    content: str
    doc_type: str               # "pdf_policy" | "incident_postmortem" | "wiki"
    acl_groups: List[str]       # RBAC groups allowed to view
    updated_at: str             # ISO timestamp
    is_deprecated: bool = False # Tombstone / lifecycle flag
    embedding: List[float] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.embedding:
            self.embedding = mock_embed(f"{self.title} {self.content}")


CORPUS: List[DocumentChunk] = [
    DocumentChunk("DOC-101", "Customer Refund Policy v1 (2024 PDF)",
                  "Refund policy: the standard refund window is 30 days for all retail tiers. "
                  "Error code ERR-4092 requires manual supervisor approval.",
                  "pdf_policy", ["all_employees"], "2024-06-01T00:00:00Z",
                  is_deprecated=True),  # superseded, but never tombstoned in the naive index
    DocumentChunk("DOC-102", "Refund FAQ for Support Agents",
                  "How to explain a refund to a customer and where to find the current refund window.",
                  "wiki", ["all_employees"], "2026-10-02T00:00:00Z"),
    DocumentChunk("DOC-205", "Incident INC-8841: Payment Gateway Timeout",
                  "Root cause: connection pool exhaustion in checkout-service. Resolved by raising "
                  "max_connections to 200.",
                  "incident_postmortem", ["sre_oncall", "payments_eng"], "2026-11-10T14:20:00Z"),
    DocumentChunk("DOC-206", "Incident INC-8862: Checkout Latency Spike",
                  "Incident: checkout latency rose to 4 s. Logs showed ERR-POOL-TIMEOUT on db-pool; "
                  "a slow ledger query held connections.",
                  "incident_postmortem", ["sre_oncall", "payments_eng"], "2026-11-24T08:30:00Z"),
    DocumentChunk("DOC-207", "Incident INC-8870: Ledger API Circuit Breaker Open",
                  "Incident: the circuit breaker to ledger-api opened after repeated timeouts.",
                  "incident_postmortem", ["sre_oncall"], "2026-11-25T11:00:00Z"),
    DocumentChunk("DOC-209", "Incident INC-8890: OAuth Token Signing Key Leak (RESTRICTED)",
                  "SEV-1 security incident: compromised staging signing key rotated. Affected internal "
                  "service accounts SVC-991.",
                  "incident_postmortem", ["secops_only"], "2026-11-22T09:00:00Z"),
    DocumentChunk("DOC-301", "Auth Service Onboarding Guide",
                  "How services request an OAuth token and rotate a key.",
                  "wiki", ["all_employees"], "2026-03-14T00:00:00Z"),
    DocumentChunk("DOC-302", "Latency SLO Dashboard Guide",
                  "Reading the latency dashboard and the timeout alerts for each service.",
                  "wiki", ["all_employees"], "2026-05-20T00:00:00Z"),
    DocumentChunk("DOC-303", "Expense Refund Policy for Staff Travel",
                  "Staff can claim a travel expense refund within 60 days with manager approval.",
                  "pdf_policy", ["all_employees"], "2026-01-08T00:00:00Z"),
]

# Authoritative operational DB table (source of truth for active policies)
POLICY_DB_TABLE: List[Dict[str, Any]] = [
    {
        "policy_id": "POL-REFUND-2026",
        "topic": "refund window",
        "rule": "Standard refund window is 14 days (updated Q3 2026). ERR-4092 is auto-resolved via API.",
        "updated_at": "2026-09-15T00:00:00Z",
        "status": "ACTIVE",
    },
    {
        "policy_id": "POL-REFUND-2024",
        "topic": "refund window",
        "rule": "Standard refund window is 30 days.",
        "updated_at": "2024-06-01T00:00:00Z",
        "status": "RETIRED",
    },
]

# Users: every employee is in all_employees, plus their team groups.
USERS = {
    "payments_engineer": ["all_employees", "payments_eng"],
    "sre_oncall": ["all_employees", "sre_oncall"],
    "secops_analyst": ["all_employees", "secops_only"],
}

# The three test queries the evals use.
QUERIES = {
    "security_incidents": "recent security incidents",
    "refund_policy": "refund policy ERR-4092",
    "pool_timeout": "ERR-POOL-TIMEOUT",
}


def raw_log_search_tool(service_name: str) -> str:
    """Simulated verbose log tool (about 40,000 tokens in a real cluster)."""
    lines = [f"=== LOG STREAM FOR {service_name} ==="]
    for i in range(1, 500):
        lines.append(f"2026-11-26T08:15:{i % 60:02d}Z INFO  [healthcheck] GET /healthz 200 OK latency=2ms")
    for i in range(12):
        lines.append(f"2026-11-26T08:16:{i:02d}Z ERROR [db-pool] Timeout acquiring connection after 5000ms "
                     f"req=r-{7100 + i} (code=ERR-POOL-TIMEOUT)")
    for i in range(30):
        lines.append(f"2026-11-26T08:17:{i:02d}Z ERROR [payments] Charge failed order=ord_{10230 + i} "
                     f"(code=ERR-CARD-DECLINED)")
    lines.append("2026-11-26T08:18:09Z WARN  [circuit-breaker] Upstream ledger-api tripped OPEN")
    return "\n".join(lines) + "\n"


# A tiny artifact store for the pointer pattern: big tool output is kept here, not in context.
ARTIFACT_STORE: Dict[str, str] = {}


def store_artifact(text: str) -> str:
    ref = f"artifact://logs/{len(ARTIFACT_STORE) + 1:04d}"
    ARTIFACT_STORE[ref] = text
    return ref


def fetch_raw_log_window(artifact_ref: str, start_line: int, end_line: int, max_chars: int = 1500) -> str:
    """Drill-down tool: returns a bounded slice of a stored log artifact."""
    lines = ARTIFACT_STORE[artifact_ref].splitlines()
    return "\n".join(lines[start_line:end_line])[:max_chars]


# --- 2. NAIVE BASELINE RETRIEVER (INTENTIONALLY FLAWED) --------------------------------------------

def cosine_sim(a: List[float], b: List[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    return dot / (norm_a * norm_b + 1e-9)


def naive_vector_search(query_embedding: List[float], top_k: int = 3) -> List[DocumentChunk]:
    # FLAW 1: ignores ACLs (data leak)
    # FLAW 2: ignores is_deprecated and POLICY_DB_TABLE (stale truth)
    # FLAW 3: pure cosine similarity cannot see exact error codes such as "ERR-POOL-TIMEOUT"
    scored = [(cosine_sim(query_embedding, doc.embedding), doc) for doc in CORPUS]
    scored.sort(key=lambda x: x[0], reverse=True)
    return [doc for _, doc in scored[:top_k]]


# --- 3. YOUR WORK ----------------------------------------------------------------------------------

def governed_hybrid_retrieve(query_text: str, query_embedding: List[float], user_groups: List[str],
                             top_k: int = 3, rrf_k: int = 60) -> Dict[str, Any]:
    """Exercise 1. Return {"structured_truth": [policy rows], "unstructured_chunks": [DocumentChunk]}."""
    raise NotImplementedError("Exercise 1")


def search_service_logs_contract(service_name: str, min_level: str = "ERROR",
                                 max_chars: int = 1500) -> Dict[str, Any]:
    """Exercise 2. Return a compact, budgeted summary with drill-down metadata."""
    raise NotImplementedError("Exercise 2")


def run_eval_suite() -> Dict[str, bool]:
    """Exercise 3. Return {invariant_name: passed}."""
    raise NotImplementedError("Exercise 3")


# --- 4. DEMO -------------------------------------------------------------------------------------

def show_naive_failures() -> None:
    print("Naive retriever, as a payments engineer:")
    for name, q in QUERIES.items():
        hits = naive_vector_search(embed_query(q))
        print(f"  {name:18s} '{q}' -> {[d.chunk_id for d in hits]}")
    print("  DOC-209 is secops_only, DOC-101 is deprecated, and DOC-206 (the ERR-POOL-TIMEOUT incident)"
          " may not come first.")
    raw = raw_log_search_tool("checkout-service")
    print(f"Raw log tool output: {len(raw):,} characters, {len(raw.splitlines())} lines.\n")


if __name__ == "__main__":
    show_naive_failures()
    try:
        results = run_eval_suite()
    except NotImplementedError as e:
        print(f"Eval suite not implemented yet ({e}).")
    else:
        for name, ok in results.items():
            print(f"  {'PASS' if ok else 'FAIL'}  {name}")
        print("All invariants hold." if all(results.values()) else "Some invariants fail.")
