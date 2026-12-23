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

Use this skill when the task involves: dank, django, python, queue, redis, task-queue.

- Source code: cloned on demand (`ensure_repo(skill)`); licence file(s): see source
- Original README: `README_source.md`

## Summary from README
.. image:: https://media.charlesleifer.com/blog/photos/huey3-logo.png *a lightweight alternative*. huey is: * a task queue * written in python * clean and simple API huey has: * support for redis (or valkey/redict), postgres, sqlite, file-system, or in-memory storage * zero dependencies (``redis-py`` required to use redis-like brokers, ``psycopg`` for postgres). * `example code `_. * `django `_ integration (native or via django.tasks) with admin integration for visibility and management. * `documentation `_. huey supports: * multi-process, multi-thread or greenlet task execution models * schedule tasks to execute at a given time, or after a given delay * schedule recurring tasks, like a crontab * automatically retry tasks that fail * task prioritization * task result storage * task expiration * task locking, rate-limits and timeouts * task pipelines and chains * groups (fan-out), chords (map / reduce) .. image:: https://i.imgur.com/2EpRs.jpg At a glance ----------- .. code-block:: python from huey import RedisHuey, crontab # Or PostgresHuey, SqliteHuey, FileHuey, etc... huey = RedisHuey('my-app', host='redis.myapp.com') @huey.task() def add_numbers(a, b): return a + b @huey.task(retries=2, retry_delay=60) def flaky_task(url): # This task might fail, in which case it will be retried up to 2 times # with a delay of 60s between retries. return this_might_fail(url) @huey.periodic_task(crontab(minute='0', hour='3')) def nightly_backup(): sync_all_data() Calling a [...]
