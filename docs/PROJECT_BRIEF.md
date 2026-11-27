# Project 13 — Team Data Management Service

**Approval status: Proposed — mentor/program approval must be obtained before treating this brief as approved.**

## Overview
A modular Python backend that enables a team to submit structured transaction datasets, validate records, retain accepted and rejected outcomes, manage accepted transactions, and inspect analytical summaries through a REST API.

## Problem
Teams handling structured CSV or JSON records need a consistent way to identify invalid data, prevent duplicate transaction IDs, retain an audit trail of rejected rows, and obtain reliable summaries.

## Objectives
- Provide documented REST endpoints with FastAPI.
- Validate transaction identifiers, dates, regions, categories, quantities, and unit prices.
- Persist accepted transactions, batch metadata, and rejected-row details.
- Prevent duplicate transaction identifiers across submissions.
- Provide pagination, filters, CRUD operations, and analytics.
- Add automated tests, GitHub Actions CI, and operational documentation.

## Scope and assumptions
- The first version handles transaction-style datasets with six required fields.
- JSON dataset submissions and raw `text/csv` submissions are supported.
- Each transaction ID is globally unique in the service.
- Authentication uses one shared bearer token as a learning-project mechanism, not multi-user identity management.
- SQLite is the local default. SQLite is used for local development and demonstration in this project.
- No personal or sensitive data is required; the included data is synthetic.

## Architecture
FastAPI routes -> Pydantic request schemas -> service-layer validation/analytics -> SQLAlchemy models/session -> SQLite or configured SQL database.

## Acceptance criteria
- Health endpoint responds without authentication.
- Protected routes reject missing/incorrect bearer credentials when configured.
- Valid rows are persisted; invalid rows are recorded with row numbers and reasons.
- Duplicate IDs are rejected across batches.
- Transaction listing supports pagination and region/category/search filters.
- Analytics returns transaction count, total revenue, and region/category summaries.
- Automated tests pass in CI.
- README and operations guide explain setup, configuration, endpoints, testing, and GitHub-based submission.

## Out of scope
Multi-tenant permissions, file storage, background queues, migrations, rate limiting, and enterprise identity management.
