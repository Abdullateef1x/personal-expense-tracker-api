# Personal Expense Tracker API
## Software Requirements Specification (SRS)

**Document status:** Initial specification  
**Project type:** Multi-user REST API  
**Primary language:** Python  
**Backend framework:** FastAPI  
**Database:** PostgreSQL  
**API version:** v1

---

# 1. Project Overview

## 1.1 Purpose

Build a secure, multi-user personal expense tracking API that allows registered users to manage their expenses, organize expenses into categories, monitor spending patterns, and export their financial records.

Each user must have an isolated financial workspace. Users must never be able to access, modify, or delete another user's data.

The application should demonstrate practical backend engineering skills, including:

- REST API design.
- Relational database modelling.
- Asynchronous database operations.
- Authentication and authorization.
- Data validation and integrity.
- Transaction management.
- Security engineering.
- Error handling.
- Automated testing.
- Containerization.
- Deployment and monitoring.

## 1.2 Target users

Individuals who want to:

- Record personal expenses.
- Organize expenses into categories.
- Review their spending history.
- Understand how much they spend over time.
- Monitor spending by category.
- Download their financial records.

## 1.3 Project scope

The initial release will be a backend REST API.

It will support:

1. User registration and authentication.
2. Email verification.
3. Expense management.
4. Category management.
5. Expense filtering and pagination.
6. Spending summaries.
7. Session management.
8. Password and email management.
9. Account deletion.
10. Security notifications.
11. Audit logging.
12. JSON and CSV data exports.
13. Health checks.
14. API documentation.

---

# 2. Functional Requirements

## 2.1 User Registration

Users must be able to create an account using an email address and password.

### Requirements

- The system must accept an email address and password.
- Email addresses must be validated.
- Email addresses must be normalized consistently.
- Email uniqueness must be case-insensitive.
- Passwords must be hashed using Argon2id.
- Plaintext passwords must never be stored.
- Newly registered accounts must initially be unverified.
- A verification email must be sent through Resend.
- The system must reject duplicate email registrations with HTTP 409 Conflict.
- Registration must not automatically authenticate an unverified account.

### Password requirements

- Minimum length: 12 characters.
- Maximum length: 128 characters.
- Uppercase letters, lowercase letters, numbers, spaces, and special characters are allowed.
- No mandatory character combinations.
- Commonly compromised passwords must be rejected using a password blocklist.
- Passwords must not be silently trimmed or modified.

### Email verification

- Verification tokens must be cryptographically random.
- Only a hash of the verification token should be stored.
- Verification links expire after 24 hours.
- Tokens must be single-use.
- Resending a verification email invalidates the previous token.
- Successful verification marks the account as verified.
- Unverified accounts must not be allowed to log in.

### Unverified account cleanup

- Unverified accounts must be deleted after 48 hours.
- Cleanup must run through a scheduled GitHub Actions workflow.
- The workflow should run hourly.
- Cleanup must be idempotent and transactional.
- The workflow must not expose secrets in logs.

## 2.2 Login and Authentication

Users authenticate using email and password.

### Requirements

- Only verified accounts may log in.
- Successful login issues an access token and refresh token.
- Access tokens expire after 15 minutes.
- Refresh tokens expire after 7 days.
- Access tokens are JWTs.
- Refresh tokens are separate credentials with a separate purpose.
- JWT signatures and expiration must be validated.
- Authentication secrets must be stored in environment variables.

### Password verification

- Password verification must use Argon2id.
- Authentication errors must not reveal whether an email address exists.
- Successful authentication resets the failed-login counter.

### Login rate limiting

- Maximum of five failed attempts per account within 15 minutes.
- Temporary lockout lasts 15 minutes.
- IP-based rate limiting must also apply.
- Account and IP protections must work together to reduce denial-of-service abuse.

## 2.3 Token Refresh and Session Management

### Refresh token rotation

- Every successful refresh replaces the previous refresh token.
- Refresh tokens must be stored in hashed form.
- Previous refresh tokens must not be reusable.
- Token replacement and revocation must be transactional.
- Concurrent refresh requests must be handled safely.
- Refresh-token reuse must trigger revocation of the affected token family.
- Other independent device sessions must remain unaffected.

### Multiple devices

Users may maintain multiple independent sessions.

Each session must contain:

- Session identifier.
- User identifier.
- Token family identifier.
- Hashed refresh token.
- Device information.
- IP address.
- Creation timestamp.
- Last activity timestamp.
- Expiration timestamp.
- Revocation timestamp, where applicable.

Device and IP metadata are informational and must not be treated as authentication credentials.

### Session management

Users must be able to:

- View their active sessions.
- See device information.
- See IP address and approximate location.
- See session creation date.
- See last activity.
- Revoke individual sessions.
- Log out of all sessions.

Approximate location may be derived from IP geolocation. It must be treated as potentially inaccurate.

### Logout endpoints

- `POST /api/v1/auth/logout`
- `POST /api/v1/auth/logout-all`

Logging out of one device revokes its token family.

Logging out everywhere revokes all sessions belonging to the authenticated user.

## 2.4 Token Storage and Browser Security

- Refresh tokens must be delivered using HttpOnly cookies.
- Production cookies must use Secure.
- SameSite configuration must be selected according to the actual frontend/API deployment domains.
- Cookie path should be restricted to the refresh endpoint where practical.
- CSRF protection must be implemented for cookie-authenticated operations.
- Access tokens must be returned in the response body.
- Frontend applications should keep access tokens in memory rather than localStorage or sessionStorage.
- Production communication must use HTTPS.
- CORS must allow only explicitly configured origins.

The final cookie configuration must account for whether the frontend and API are same-site or cross-site.

## 2.5 Password Reset

Users must be able to reset forgotten passwords through email.

### Workflow

1. User submits an email address.
2. System generates a cryptographically random reset token.
3. System stores only the token hash.
4. System sends a password-reset email.
5. User submits the token and new password.
6. System validates the token.
7. System hashes the new password using Argon2id.
8. System invalidates the reset token.
9. System revokes all active refresh-token families.

### Requirements

- Reset tokens must be single-use.
- Tokens must expire.
- Issuing a new reset token invalidates previous outstanding reset tokens.
- Responses must not disclose whether an account exists.
- Password requirements must be identical to registration requirements.

The exact reset-token lifetime remains an implementation decision.

## 2.6 Password Change

Authenticated users may change their passwords.

Requirements:

- Current password must be provided.
- Current password must be verified.
- New password must satisfy password requirements.
- New password must be hashed using Argon2id.
- All active sessions, including the current session, must be revoked.
- The user must authenticate again.
- A security notification email must be sent.

## 2.7 Email Address Change

Users may change their registered email address.

### Workflow

1. User submits the new email address and current password.
2. System verifies the current password.
3. System checks whether the new email is available.
4. System generates an email-change verification token.
5. System sends verification to the new email address.
6. User verifies the new address.
7. System atomically replaces the old email address.

### Requirements

- Existing email remains active until the new email is verified.
- New email addresses must be unique case-insensitively.
- Tokens must be hashed in storage.
- Tokens must be single-use and expire.
- A new request invalidates the previous pending request.
- The operation must be transactional.
- Security notifications must be sent.

## 2.8 Category Management

Users must be able to create, retrieve, list, rename, and delete categories.

### Category attributes

- `id`: UUID.
- `user_id`: UUID foreign key.
- `name`: string, maximum 50 characters.
- `created_at`: timestamp.
- `updated_at`: timestamp.

### Category creation

- Category names must be trimmed.
- Consecutive spaces must be normalized.
- Accented letters are allowed.
- Numbers and unsupported special characters are rejected.
- Spaces, underscores, and hyphens are allowed.
- Separators cannot appear at the beginning or end.
- Separators cannot appear beside spaces or consecutively.
- Category names must be unique per user, case-insensitively.

### Category listing

- Users can list all their categories.
- Categories are not paginated in v1.
- An empty collection returns HTTP 200 with an empty array.

### Category renaming

- Users can rename their own categories.
- Renaming a category must not modify associated expense records.
- Expense responses must display the category's current name.
- Duplicate names must be rejected.

### Category deletion

- Users can permanently delete their own categories.
- Deleting a category permanently deletes its associated expenses.
- The backend must enforce deletion rules.
- The frontend should request confirmation if expenses are associated with the category.
- If no expenses exist, deletion can proceed immediately.
- Deletion must be atomic.
- PostgreSQL foreign keys must enforce cascading deletion.
- ORM relationship configuration must be coordinated with database cascade behaviour.

## 2.9 Expense Management

Users must be able to create, retrieve, list, update, and permanently delete expenses.

### Expense attributes

- `id`: UUID.
- `user_id`: UUID foreign key.
- `category_id`: UUID foreign key.
- `amount_kobo`: BIGINT.
- `description`: optional string, maximum 250 characters.
- `expense_date`: date.
- `created_at`: timestamp.
- `updated_at`: timestamp.

### Expense creation

The API accepts monetary amounts in naira.

The database stores amounts as integer kobo.

Example request:

```json
{
  "amount": 1500.50,
  "category_id": "some-uuid",
  "description": "Lunch",
  "expense_date": "2026-12-03"
}
```

The database stores:

```text
amount_kobo = 150050
```

### Monetary validation

- Amount must be greater than zero.
- Amount must not be negative.
- Amount must not be zero.
- Maximum two decimal places.
- Floating-point arithmetic must not be used for monetary calculations.
- Python Decimal must be used.
- Amount must be converted to integer kobo before persistence.
- PostgreSQL must enforce `CHECK (amount_kobo > 0)`.

### Description validation

- Description is optional.
- Omitted description is stored as NULL.
- Maximum 250 characters.
- Whitespace-only descriptions are rejected.

### Expense date

- Required.
- Date-only value.
- Future dates are allowed.
- Server-generated timestamps must not be controlled by clients.

### Category validation

- Category must exist.
- Category must belong to the authenticated user.
- PostgreSQL foreign keys must enforce referential integrity.
- Database constraints must also prevent an expense from referencing another user's category.

### Expense updates

- Updates use PATCH semantics.
- Only supplied fields are modified.
- Omitted fields remain unchanged.
- Explicitly supplied null values are handled according to each field's validation rules.
- Category ownership must be revalidated when changing the category.
- `updated_at` changes only when an editable value actually changes.

### Expense deletion

- Permanent deletion.
- No soft deletion.
- No recycle bin.
- Missing expenses return HTTP 404.

## 2.10 Expense Listing, Filtering, and Pagination

Users must be able to retrieve their expenses using pagination and optional filters.

### Query parameters

- `category_id`
- `start_date`
- `end_date`
- `page`
- `page_size`

### Requirements

- Default page size: 20.
- Maximum page size: 100.
- Invalid page sizes must produce validation errors rather than silently changing the request.
- Category and date filters must be combinable.
- Date boundaries are inclusive.
- Start date greater than end date returns a validation error.
- All queries must be restricted to the authenticated user.

### Ordering

Results must use fixed ordering:

1. `expense_date DESC`
2. `created_at DESC`
3. `id DESC`

The final UUID tie-breaker ensures deterministic ordering.

### Response structure

```json
{
  "items": [],
  "total": 45,
  "page": 2,
  "page_size": 20
}
```

Empty expense collections return HTTP 200 with an empty `items` array.

## 2.11 Spending Summaries

Users must be able to retrieve spending summaries.

### Required summaries

1. Total spending across all expenses.
2. Spending grouped by category.
3. All-time summaries.
4. Date-range summaries.

### Requirements

- All summaries must be scoped to the authenticated user.
- Date ranges must have inclusive boundaries.
- Calculations must use integer kobo internally.
- Results must be converted to naira for API responses.
- Category grouping must use the current category name.
- Empty summaries return HTTP 200.

Example:

```json
{
  "total_spending": 0.00,
  "spending_by_category": []
}
```

Category-specific summary filtering is not included in the initial scope.

## 2.12 Data Export

Users must be able to export their financial records.

### Supported formats

- JSON.
- CSV.

### JSON export

Must preserve structured records and relationships.

### CSV export

Must be compatible with spreadsheet applications.

### Requirements

- Exports must include only the authenticated user's data.
- Exports must include relevant expense and category information.
- Authentication credentials and secrets must never be included.
- Export operations must respect user ownership.
- The export process must not expose another user's data.

Whether exports are generated synchronously or through a background worker remains to be decided.

## 2.13 Account Deletion

Users must be able to permanently delete their accounts.

There is no temporary account deactivation feature.

### Requirements

- Current password confirmation is required.
- Deletion is permanent.
- All expenses are deleted.
- All categories are deleted.
- All active sessions are revoked and removed.
- Refresh tokens are deleted.
- Verification and reset tokens are deleted.
- Pending email-change tokens are deleted.
- Account deletion must be transactional.

### Audit log exception

Security audit records are retained separately.

- Direct identifiers must be removed or anonymized where appropriate.
- Audit records are retained for 90 days after account deletion.
- After the retention period, records are permanently deleted.
- Access is restricted to authorized administrators.
- Applicable legal requirements take precedence where they require a different retention period.

## 2.14 Security Notifications

Security notification emails must be sent through Resend for important events.

Events include:

- New login from a device.
- Password changes.
- Password resets.
- Email changes.
- Logout from all devices.
- Suspicious refresh-token reuse.

Requirements:

- Notifications must not contain passwords or authentication tokens.
- Email content must clearly explain the event.
- Relevant recovery or security-settings links should be included where appropriate.
- Failed login notifications should be grouped or rate-limited to prevent email flooding.

## 2.15 Audit Logging

The system must maintain an audit trail of sensitive account and authentication events.

Events include:

- Successful logins.
- Failed logins.
- Password changes.
- Password resets.
- Email changes.
- Session creation.
- Session revocation.
- Account deletion.
- Refresh-token reuse detection.

Audit records should include:

- Event type.
- Timestamp.
- Outcome.
- Affected user reference where available.
- Relevant contextual information, such as IP address.

Requirements:

- Never log passwords.
- Never log raw authentication tokens.
- Never log secrets.
- Keep audit records separate from ordinary application logs.
- Ordinary users must not be able to modify or delete audit records.
- Apply the 90-day post-deletion retention policy.

---

# 3. Non-Functional Requirements

## 3.1 Performance

Initial performance targets:

| Operation | Target |
|---|---|
| Ordinary CRUD operations | Under 200 ms server-side |
| Filtered and paginated expense listing | Under 1 second server-side |

These are initial targets, not guarantees.

Performance testing must eventually define:

- Concurrent users.
- Dataset size.
- Request volume.
- Query distribution.
- Test environment.
- Percentile latency targets.

## 3.2 Security

The application must:

- Use HTTPS in production.
- Hash passwords using Argon2id.
- Hash refresh and verification tokens before storage.
- Validate JWT signatures and expiration.
- Enforce ownership at the database query level.
- Use secure cookie configuration.
- Protect cookie-authenticated endpoints against CSRF.
- Enforce rate limits.
- Validate all incoming requests.
- Avoid exposing stack traces or internal errors.
- Avoid leaking information about other users' resources.
- Keep secrets out of source control.
- Apply least-privilege access to sensitive operations.

## 3.3 Reliability and Data Integrity

- Database operations involving multiple related changes must use transactions.
- Failed transactions must roll back.
- Database constraints must enforce critical invariants.
- Migrations must be version-controlled.
- Scheduled cleanup must be idempotent.
- Background work must have clearly defined failure behaviour.
- Refresh-token rotation must handle concurrency safely.

## 3.4 Maintainability

The application must use a modular architecture.

Proposed structure:

```text
expense-tracker-api/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── core/
│   │   ├── config.py
│   │   └── exceptions.py
│   ├── database/
│   │   ├── connection.py
│   │   └── dependencies.py
│   ├── models/
│   │   ├── user.py
│   │   ├── expense.py
│   │   ├── category.py
│   │   └── session.py
│   ├── schemas/
│   │   ├── user.py
│   │   ├── expense.py
│   │   ├── category.py
│   │   └── auth.py
│   ├── routers/
│   │   ├── auth.py
│   │   ├── users.py
│   │   ├── expenses.py
│   │   ├── categories.py
│   │   ├── summaries.py
│   │   └── exports.py
│   └── services/
│       ├── auth_service.py
│       ├── user_service.py
│       ├── expense_service.py
│       ├── category_service.py
│       ├── summary_service.py
│       └── export_service.py
├── tests/
├── alembic/
├── .env.example
├── .gitignore
├── Dockerfile
├── compose.yaml
├── alembic.ini
├── pyproject.toml
└── README.md
```

This is a proposed structure, not an instruction to create every file immediately.

## 3.5 Scalability

- Use asynchronous database access.
- Use connection pooling.
- Use one AsyncSession per request.
- Never share an AsyncSession across concurrent tasks.
- Use Redis/Valkey for shared rate-limit state.
- Create indexes based on actual query patterns.
- Avoid unnecessary infrastructure in the first release.

## 3.6 Observability

The application must:

- Log application errors internally.
- Avoid logging secrets and sensitive credentials.
- Expose health endpoints.
- Distinguish application liveness from database readiness.
- Record important security events through the audit system.

---

# 4. Technical Requirements and Constraints

## 4.1 Backend

- Python.
- FastAPI.
- SQLModel.
- Pydantic.
- Pydantic Settings.
- Async SQLAlchemy functionality underneath SQLModel.

API schemas must be kept separate from database models.

## 4.2 Database

PostgreSQL.

Requirements:

- UUID identifiers generated in Python.
- BIGINT for integer kobo amounts.
- Foreign keys.
- Unique constraints and indexes.
- CHECK constraints.
- Database-managed timestamps.
- Trigger to update `updated_at` only when editable values actually change.
- Transactional operations.

### Important multi-user integrity rule

An expense must never reference a category belonging to another user.

A possible database solution is a composite foreign key:

```text
Expense(category_id, user_id)
    REFERENCES Category(id, user_id)
```

This requires a corresponding unique constraint on the category's `(id, user_id)` pair.

Evaluate this design alongside application-level ownership validation.

## 4.3 Migrations

Alembic must be used exclusively for database schema creation and modification.

Requirements:

- Connect Alembic to SQLModel metadata.
- Support asynchronous PostgreSQL configuration.
- Review autogenerated migrations.
- Keep migrations under version control.
- Test upgrades and downgrades where practical.
- Do not use `SQLModel.metadata.create_all()` as the production schema-management mechanism.

## 4.4 Database Environments

Maintain separate environments:

**Development**
- Local PostgreSQL through Docker.

**Testing**
- Dedicated PostgreSQL test database.

**Production**
- Hosted persistent PostgreSQL.

Never run tests against production data.

## 4.5 Database Sessions and Connection Pooling

- Use `create_async_engine`.
- Configure connection pooling appropriately.
- Create one AsyncSession per request.
- Use explicit transaction boundaries.
- Dispose of the engine during application shutdown.
- Background tasks accessing the database must create their own sessions.

## 4.6 Configuration

Use Pydantic Settings.

Configuration includes:

- Database URL.
- JWT signing secrets.
- Access-token lifetime.
- Refresh-token lifetime.
- Resend API key.
- CORS origins.
- Environment.
- Redis/Valkey URL.
- Other security and application settings as required.

Local development uses `.env`.

Production secrets must be configured through the hosting provider.

An `.env.example` file must contain placeholders, not real secrets.

## 4.7 Containerization

Use Docker and Docker Compose.

Local development services:

- FastAPI application.
- PostgreSQL.
- Redis/Valkey.

Production configuration must be separated from development configuration.

## 4.8 Background Processing

FastAPI BackgroundTasks may be used initially for lightweight, non-durable work.

They are not suitable for tasks that must survive application crashes.

Scheduled unverified-account cleanup will use GitHub Actions hourly.

If more substantial background processing becomes necessary, evaluate a dedicated worker and task queue.

---

# 5. API Design Requirements

## 5.1 Versioning

All business endpoints must use:

`/api/v1/`

Health endpoints remain outside the versioned prefix.

Examples:

```text
GET /health/live
GET /health/ready

POST /api/v1/auth/register
POST /api/v1/auth/login

GET /api/v1/expenses
POST /api/v1/expenses

GET /api/v1/categories
POST /api/v1/categories

GET /api/v1/summaries
```

Non-breaking changes remain in v1.

Breaking API changes require a new version.

## 5.2 Error Responses

Use a consistent JSON error structure.

Example:

```json
{
  "error": {
    "code": "CATEGORY_NOT_FOUND",
    "message": "The requested category does not exist."
  }
}
```

### HTTP status codes

| Status | Meaning |
|---|---|
| 200 | Successful request |
| 201 | Resource created |
| 204 | Successful operation without response body |
| 400 | Invalid operation or request state |
| 401 | Missing or invalid authentication |
| 403 | Authenticated but forbidden operation where appropriate |
| 404 | Resource not found or not accessible |
| 409 | Resource conflict |
| 422 | Validation error |
| 429 | Rate limit exceeded |
| 500 | Unexpected internal error |
| 503 | Service unavailable |

For resource ownership violations, return 404 rather than revealing another user's resource exists.

Successful resource responses should be direct, not wrapped in a generic `data` property.

Collection responses should use the agreed pagination structure where pagination applies.

## 5.3 Documentation

- Swagger UI at `/docs`.
- OpenAPI specification at `/openapi.json`.
- Document request bodies.
- Document response schemas.
- Document query parameters.
- Document authentication requirements.
- Document expected status codes.
- Document error responses.
- Maintain a Postman collection for API testing.

---

# 6. Database Indexing Requirements

Indexes must be based on expected query patterns rather than indiscriminately indexing every column.

Initial candidates:

- Case-insensitive unique index on user email.
- User and category name uniqueness.
- Expense `(user_id, expense_date, created_at, id)`.
- Expense `(user_id, category_id)`.
- Expense `(user_id, expense_date)`.
- Session and refresh-token lookup fields.
- Token expiration and cleanup lookup fields.

Use `EXPLAIN ANALYZE` to evaluate actual query plans.

Revisit indexes as query patterns and data volumes evolve.

---

# 7. Testing Requirements

Use:

- pytest.
- HTTPX.
- pytest-asyncio.
- Real PostgreSQL test database.

Redis/Valkey-dependent features should also be tested against a real or appropriately isolated Redis-compatible test instance.

## 7.1 Unit tests

Test individual business rules, validators, services, and utility functions.

## 7.2 Integration tests

Test:

- Database constraints.
- Foreign keys.
- Cascading deletion.
- Transaction rollback.
- Database triggers.
- Async database interactions.
- Token persistence and rotation.

## 7.3 API tests

Test:

- Registration.
- Verification.
- Login.
- Logout.
- Refresh.
- Password reset.
- Password change.
- Email change.
- Expense CRUD.
- Category CRUD.
- Filtering.
- Pagination.
- Spending summaries.
- Export operations.
- Account deletion.

## 7.4 Security tests

Particular attention must be paid to:

- User A attempting to access User B's expense.
- User A attempting to modify User B's category.
- Cross-user category references.
- Reusing expired refresh tokens.
- Reusing rotated refresh tokens.
- Concurrent refresh requests.
- Brute-force login attempts.
- CSRF protection.
- Duplicate registration races.
- Category uniqueness races.
- Account deletion and session revocation.

## 7.5 CI

GitHub Actions must run on pushes and pull requests.

Checks include:

- Ruff formatting.
- Ruff linting.
- mypy.
- Unit tests.
- Integration tests.
- API tests.
- Migration checks.

---

# 8. Deployment Requirements

## Initial deployment plan

- FastAPI application hosted on Render.
- Persistent PostgreSQL from a separate provider.
- Dockerized application.
- Production environment variables configured securely.
- HTTPS enabled.
- Alembic migrations executed during deployment.
- Health checks configured.
- GitHub Actions used for CI and scheduled cleanup.

Render's free PostgreSQL service has a limited lifetime, so production database persistence must be handled separately.

The persistent database provider remains to be selected.

---

# 9. Acceptance Criteria

The initial release is considered complete when the following conditions are satisfied.

## Authentication

- [ ] A user can register.
- [ ] Duplicate emails are rejected.
- [ ] Verification emails are sent.
- [ ] Verification tokens expire and cannot be reused.
- [ ] Unverified accounts cannot log in.
- [ ] Verified users can log in.
- [ ] Access and refresh tokens work correctly.
- [ ] Refresh-token rotation works.
- [ ] Reuse detection revokes the affected token family.
- [ ] Multiple independent device sessions work.
- [ ] Individual and global logout work.
- [ ] Password reset works.
- [ ] Password change works.
- [ ] Email change works.
- [ ] Rate limiting works.

## Categories

- [ ] Users can create categories.
- [ ] Users can list their categories.
- [ ] Users can retrieve an individual category.
- [ ] Users can rename categories.
- [ ] Duplicate names are rejected case-insensitively.
- [ ] Users can delete categories.
- [ ] Associated expenses are deleted atomically.
- [ ] Cross-user category access is prevented.

## Expenses

- [ ] Users can create expenses.
- [ ] Monetary validation works correctly.
- [ ] Amounts are stored in kobo.
- [ ] Users can retrieve individual expenses.
- [ ] Users can list expenses.
- [ ] Users can update expenses using PATCH.
- [ ] Users can permanently delete expenses.
- [ ] Category ownership is enforced.
- [ ] Date and category filters work.
- [ ] Pagination works.
- [ ] Deterministic ordering works.
- [ ] Cross-user access is prevented.

## Summaries and exports

- [ ] Total spending is calculated correctly.
- [ ] Spending by category is calculated correctly.
- [ ] All-time summaries work.
- [ ] Date-range summaries work.
- [ ] Empty summaries return zero values.
- [ ] JSON export works.
- [ ] CSV export works.
- [ ] Exports contain only the authenticated user's data.

## Account and security

- [ ] Users can view active sessions.
- [ ] Users can revoke individual sessions.
- [ ] Security notifications are delivered.
- [ ] Sensitive events are audited.
- [ ] Account deletion works.
- [ ] Related financial and authentication data is deleted.
- [ ] Audit records are anonymized appropriately and retained for 90 days.
- [ ] Retained audit records are permanently deleted after the retention period, subject to legal requirements.

## Operations

- [ ] Health checks work.
- [ ] Swagger documentation is complete.
- [ ] Postman collection is available.
- [ ] Database migrations work.
- [ ] Automated tests pass.
- [ ] CI pipeline passes.
- [ ] Production deployment works.

---

# 10. Explicitly Out of Scope for v1

The following features are not part of the initial release:

- Frontend application.
- Two-factor authentication.
- Recurring expenses.
- Budget creation and tracking.
- Income tracking.
- Bank account integrations.
- Automatic bank transaction imports.
- Multi-currency support.
- Currency conversion.
- Receipt image uploads.
- Receipt OCR.
- Shared household accounts.
- Group expenses.
- Expense splitting.
- Soft deletion.
- Account deactivation.
- User-created custom reporting dashboards.

These may be considered for future versions.

---

# 11. Unresolved Engineering Decisions

These decisions must be investigated before implementing the affected components. They are deliberately not presented as confirmed requirements.

1. Exact database provider for production.
2. Exact session and refresh-token database schema.
3. Transaction and concurrency strategy for refresh rotation.
4. Verification and password-reset token lifetimes beyond the already-defined email verification lifetime.
5. Final cookie SameSite configuration based on deployment domains.
6. CSRF protection mechanism.
7. Security notification retry and delivery-failure strategy.
8. Export generation strategy: synchronous or background.
9. Audit-log schema and anonymization implementation.
10. Concrete performance-test workload.
11. Dependency versions and exact package selection.
12. Backup and database recovery strategy.

---

# 12. Engineering Principles

The implementation must follow these principles:

1. Validate input at the API boundary.
2. Enforce critical data integrity rules in PostgreSQL.
3. Never rely exclusively on frontend validation.
4. Enforce ownership in database queries.
5. Use transactions for operations involving multiple related writes.
6. Never expose internal errors or secrets.
7. Avoid unnecessary abstractions and infrastructure.
8. Keep database models separate from API schemas.
9. Test failure scenarios, not only successful operations.
10. Make architectural decisions based on requirements and tradeoffs.
11. Document important decisions and assumptions.
12. Prefer simple, maintainable solutions that satisfy the actual requirements.

**Definition of success:** A secure, tested, documented, deployable, multi-user expense tracking API with reliable data isolation, correct financial calculations, and maintainable architecture.