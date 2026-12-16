---
name: liam-hq-liam
description: Automatically generates beautiful and easy-to-read ER diagrams from your database.
source: https://github.com/liam-hq/liam
license: Apache-2.0
stars: 5199
language: TypeScript
topics: data-visualization, database, database-schema, documentation, documentation-tool, entity-relationship-diagram, er-diagram, erd, nodejs, orm, postgresql, prisma, react-flow, reactjs, ruby-on-rails, sql, tbls, typescript, visualization, webassembly
saved: 2026-12-15
---

# liam-hq/liam

## Summary
Liam ERD automatically generates beautiful, interactive, and easy-to-read Entity-Relationship (ER) diagrams from database schemas. It supports reverse engineering schemas with zero configuration, featuring high performance for 100+ tables, interactive panning/zooming/filtering via React Flow, and seamless integration for both public and private repositories.

## When to use
Use this skill when the task involves:
- Generating or visualizing Entity-Relationship diagrams (ERDs) from database schemas (SQL, Prisma, Ruby on Rails, tbls, etc.).
- Documenting database structures and database schemas for software architecture diagrams.
- Inspecting and visualizing complex database relationships in Node.js or web-based environments.

## How to use
The skill includes helper scripts and CLI tools to interact with Liam ERD workflows.

### Quick Start (Public Repositories)
To view schema files for public repositories directly through Liam, insert `liambx.com/erd/p/` into your schema file's URL:
```text
# Original: https://github.com/user/repo/blob/master/db/schema.rb
# Modified: https://liambx.com/erd/p/github.com/user/repo/blob/master/db/schema.rb
```

### CLI Setup (Private Repositories)
For private repositories or local database setups, run the interactive CLI initialization:
```bash
npx @liam-hq/cli init
```

### Using Helper Scripts
If available, use `liam_helper.py` to programmatically interact with or parse configurations for Liam ERD:
```bash
python3 liam_helper.py --help
```

## Limitations
- Requires a valid, parseable database schema format (such as Prisma, Rails `schema.rb`, or standard SQL definitions).
- Private repository setup requires appropriate CLI authentication and permissions (`npx @liam-hq/cli init`).
- Operates within sandbox execution limits and free-tier constraints.