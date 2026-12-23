---
name: coleifer-huey
description: a little task queue for python
source: https://github.com/coleifer/huey
license: MIT
stars: 6085
language: Python
topics: dank, django, python, queue, redis, task-queue
saved: 2026-12-23
---

# coleifer/huey

## Summary
Huey is a lightweight alternative task queue written in Python with a clean and simple API. It supports multiple storage backends including Redis, Valkey, Redict, PostgreSQL, SQLite, file-system, and in-memory storage. Huey offers zero external dependencies (though `redis-py` or `psycopg` may be required depending on the chosen broker). Features include multi-process, multi-thread, or greenlet task execution models, delayed and scheduled execution, crontab-like recurring tasks, automatic retries, task prioritization, result storage, expiration, locking, rate-limits, timeouts, pipelines, chains, fan-out groups, and chords (map/reduce). It also includes native Django integration.

## When to use
- Implementing background task processing and asynchronous job queues in Python applications.
- Scheduling delayed or recurring tasks (crontab-style) without heavy infrastructure.
- Managing task pipelines, chains, and fan-out/map-reduce workflows.
- Integrating simple task queues into Django projects.

## How to use
Huey can be used directly in Python code by instantiating a broker-specific huey object and registering tasks via decorators.

### Example Code
```python
from huey import RedisHuey, crontab

# Initialize the huey task queue with a Redis broker
huey = RedisHuey('my-app', host='localhost')

@huey.task()
def add_numbers(a, b):
    return a + b

@huey.task(retries=2, retry_delay=60)
def flaky_task(url):
    # Retries up to 2 times with a 60s delay on failure
    return do_something(url)

@huey.periodic_task(crontab(minute='0', hour='3'))
def nightly_backup():
    sync_all_data()
```

### Existing scripts
- `huey_helper.py`: Utility script for managing or interacting with huey tasks within the project environment.

## Limitations
- Requires a compatible backend broker (such as Redis, PostgreSQL, or SQLite) running and accessible for task distribution and storage.
- Python-centric; does not natively support cross-language task workers out of the box.