# Daywell implementation and intern plan

## Goal and delivery

Deliver a browser-based leave and attendance portal that employees can use daily and managers can review without spreadsheets. The MVP is implemented with Django, HTML templates, CSS, JavaScript, and SQLite. The build includes demo data, database migrations, automated tests, and a Windows launcher.

## Users and permissions

| Capability | Employee | Manager | HR / superuser |
| --- | --- | --- | --- |
| Record own attendance | Yes | Yes | Yes |
| Request or cancel own eligible leave | Yes | Yes | Yes |
| View team availability without private reasons | Own team | Direct reports | All active employees |
| Review leave | No | Direct reports | All employees except self |
| Export attendance reports | No | Direct reports | All active employees |
| Maintain people, holidays, and allowances | No | No | Through Django admin with staff permissions |

HR portal access comes from the HR role or superuser status. Django admin access separately requires staff status and appropriate Django permissions; the demo HR account is a superuser.

## Architecture

```mermaid
flowchart LR
    Browser[Browser: HTML / CSS / JavaScript] --> Routes[Django URLs and authenticated views]
    Routes --> Forms[Django form validation]
    Forms --> Services[Leave and attendance services]
    Routes --> Services
    Services --> ORM[Django ORM and transactions]
    ORM --> DB[(SQLite)]
    HR[HR administrator] --> Admin[Django admin]
    Admin --> ORM
```

Templates render page state on the server. JavaScript enhances mobile navigation, cancellation confirmation, and working-day estimates; server validation remains authoritative. No third-party frontend build system or cloud service is needed for the MVP.

## Data model

| Entity | Main data | Important relationship or constraint |
| --- | --- | --- |
| Employee | Django account, role, department, job title | One reporting manager; password hashes use Django authentication |
| Holiday | Name, date | Unique date |
| LeaveAllowance | Employee, year, leave type, days | Unique employee + year + type |
| LeaveRequest | Type, dates, saved working days, reason, state, reviewer | Date validation; application-level overlap and balance checks |
| Attendance | Employee, date, check-in/out, location | Unique employee + date; one open shift; checkout cannot precede check-in |

## Main workflows

**Leave:** validate dates and allowance → reserve days in a pending request → authorized approval or rejection → display status and review note. Cancellation releases reserved or approved days for eligible future/today requests. Self-approval and repeat review are blocked.

**Attendance:** validate employee and current state → check in using the server timestamp → display open workday → check out → save duration. Database constraints back up the service rules. Midnight does not silently close an open workday.

**Administration:** provision accounts → assign reporting managers → configure company holidays → set annual allocations. Leave decisions go through the portal rather than direct admin edits.

## Suggested five-week intern assignment

This is a suggested learning schedule for three interns, not a claim about time already spent. Rotate feature ownership so every intern implements backend, database, templates, and tests.

| Week | Intern A | Intern B | Intern C | Review milestone |
| --- | --- | --- | --- | --- |
| 1 | Employee model and authentication | App shell, navigation, form styling | Schema, migrations, demo seed | All roles can sign in; team boundaries are clear |
| 2 | Attendance service and constraints | Attendance screen and filters | Attendance tests and duration edge cases | Check-in/out works; duplicate and invalid records fail |
| 3 | Leave form and working-day rules | Balances, history, cancellation UI | Overlap, allowance, and holiday tests | Pending days reserve correctly; cancellation restores balance |
| 4 | Review permissions and decisions | Approvals and team calendar | Monthly reports and CSV export | Managers cannot access another manager's requests |
| 5 | Integration and deployment preparation | Responsive and accessibility fixes | End-to-end checks and documentation | Complete demo, passing tests, and reproducible setup |

## Acceptance criteria

- A fresh checkout starts using the README instructions and migrations.
- Employees can record one workday and view their own monthly history.
- Requests count only working days and respect yearly allowance.
- Pending and approved leave cannot overlap; pending requests reserve days.
- Managers review only their direct reports; nobody approves themselves.
- Rejections require a note; users see their request's review result.
- Employee calendar views show approved time off without private reasons.
- Reports are scoped to authorized employees and export valid CSV.
- Keyboard focus is visible; navigation and forms work on mobile and desktop.
- Tests cover permissions and business rules rather than only happy-path page loads.

## Validation

`python manage.py check` and `python manage.py test portal` verify configuration, rendering, permissions, leave rules, attendance constraints, and CSV safety. Browser review covers the real rendered interface at desktop and mobile sizes. Current outcomes are recorded in `VALIDATION.md`.

## Deliberate MVP limits

Whole-day leave, a Monday–Friday week, one reporting manager, and one attendance record per day keep the assignment bounded. No payroll, biometric devices, multi-level approvals, break tracking, carry-forward accrual, email delivery, formal audit log, or attendance correction workflow is included. Those are separate extensions after the core workflow is accepted.
