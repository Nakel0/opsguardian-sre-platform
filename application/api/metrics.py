from prometheus_client import Counter, Histogram


TRANSACTIONS_CREATED = Counter(
    "opsguardian_transactions_created_total",
    "Total number of successfully created transactions"
)

TRANSACTION_ERRORS = Counter(
    "opsguardian_transaction_errors_total",
    "Total number of transaction operation errors",
    ["operation"]
)

CACHE_HITS = Counter(
    "opsguardian_cache_hits_total",
    "Total number of Redis cache hits"
)

CACHE_MISSES = Counter(
    "opsguardian_cache_misses_total",
    "Total number of Redis cache misses"
)

CACHE_ERRORS = Counter(
    "opsguardian_cache_errors_total",
    "Total number of Redis cache operation errors",
    ["operation"]
)

TRANSACTION_DURATION = Histogram(
    "opsguardian_transaction_duration_seconds",
    "Transaction operation duration in seconds",
    ["operation"]
)
