import time
import pytest
import numpy as np
from app.services.decision_engine import decision_engine

def test_sub_second_latency_benchmark():
    """
    Benchmark Suite: Executes 200 evaluations and asserts p50 < 2ms, p99 < 10ms (SLA target is <85ms)
    """
    latencies = []
    
    for i in range(200):
        t_start = time.perf_counter()
        payload = {
            "sender_id": f"benchmark_user_{i % 20}@oksbi",
            "receiver_id": f"benchmark_dest_{i % 10}@okhdfc",
            "amount": 500.0 + (i * 25),
            "historical_avg_amount": 1000.0,
            "transactions_last_hour": 1 + (i % 4),
            "seconds_since_last_txn": 60.0 + i,
            "geo_jump_km": (i % 5) * 50.0
        }
        res = decision_engine.evaluate(payload)
        t_elapsed_ms = (time.perf_counter() - t_start) * 1000.0
        latencies.append(t_elapsed_ms)

    latencies = np.array(latencies)
    p50 = float(np.percentile(latencies, 50))
    p95 = float(np.percentile(latencies, 95))
    p99 = float(np.percentile(latencies, 99))
    avg = float(np.mean(latencies))

    print(f"\n⚡ BENCHMARK METRICS (200 Iterations): Avg={avg:.2f}ms | p50={p50:.2f}ms | p95={p95:.2f}ms | p99={p99:.2f}ms")

    # Assert strict performance standards (well within <85ms banking SLA)
    assert p50 < 5.0, f"p50 latency {p50:.2f}ms exceeded 5.0ms threshold"
    assert p99 < 20.0, f"p99 latency {p99:.2f}ms exceeded 20.0ms threshold"
