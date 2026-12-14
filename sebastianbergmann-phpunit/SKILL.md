---
name: sebastianbergmann-phpunit
description: The PHP Unit Testing framework.
source: https://github.com/sebastianbergmann/phpunit
license: BSD-3-Clause
stars: 20067
language: PHP
topics: php, phpunit, testing-tools
saved: 2026-12-14
---

# sebastianbergmann/phpunit

Use this skill when the task involves: php, phpunit, testing-tools.

- Source code: cloned on demand (`ensure_repo(skill)`); licence file(s): see source
- Original README: `README_source.md`

## Summary from README
PHPUnit is a programmer-oriented testing framework for PHP, implementing the xUnit architecture. It allows developers to write unit tests to verify the behavior of their PHP code, ensuring code quality and maintainability.

## When to use
- Writing and executing unit tests for PHP applications or libraries.
- Integrating automated testing into CI/CD pipelines for PHP projects.
- Analyzing code behavior and verifying assertions using PHPUnit assertions and mocks.

## How to use
To run simulations or interact with the repository using the provided helper script:
```bash
python3 phpunit_sim.py
```

To install and use PHPUnit directly via Composer in a project:
```bash
composer require --dev phpunit/phpunit
vendor/bin/phpunit --version
```

To run tests using PHPUnit:
```bash
vendor/bin/phpunit tests/
```

## Limitations
- Requires a compatible PHP version installed in the execution environment.
- Complex test environments or legacy codebases may require custom bootstrapping configuration (`phpunit.xml`).