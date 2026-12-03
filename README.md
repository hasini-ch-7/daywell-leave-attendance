# Daywell — Leave & Attendance Portal

A Python full stack application for a software company's employees, managers, and HR team. Employees record their workday and request leave; managers review requests; HR manages people, holidays, and yearly leave allowances.

Built as an approachable intern project with **Django 5.2**, server-rendered **HTML**, **CSS**, **JavaScript**, and **SQLite**. The responsive interface uses pine green navigation and locally bundled fonts. There is no Node.js build step or external service required for the local app.

## Features

- **Overview:** leave balances, today's attendance, upcoming holidays, recent requests, and a weekly team availability strip.
- **Attendance:** office or remote check-in, check-out, elapsed time, and monthly history.
- **Leave:** annual, sick, and personal leave; automatic working-day calculation; request status; review notes; cancellation.
- **Approvals:** managers review their direct reports; HR can review across teams. Self-approval is blocked.
- **Calendar:** approved team leave and editable company holidays. Private leave reasons are not displayed in the shared calendar.
- **People:** searchable directory scoped to the employee's team, manager's reports, or all employees for HR.
- **Reports:** monthly attendance and leave totals, with CSV export for managers and HR.
- **HR administration:** Django admin for employee accounts, reporting managers, holidays, and per-person annual allowances.
- **Accounts:** session-based sign-in, POST sign-out, and password changes.

## Requirements

- Python **3.11 or newer** supported by Django 5.2; Python 3.11 or 3.12 is suitable.
- An internet connection for the first dependency installation.
- A modern browser.

The tested development environment is Windows with Python 3.11.9. Required packages are pinned in `requirements.txt`.

## Quick start on Windows

1. Download or clone this repository and open its project folder.
2. Double-click **`start.cmd`**.
3. Open **http://127.0.0.1:8000/**.

The launcher creates `.venv`, installs dependencies, runs migrations, seeds a new database with fictional demo records, and starts the local server. The first run takes longer because packages must be installed. Keep the terminal open while using the application. Press **Ctrl+C** to stop it.

If the launcher cannot find Python, install Python and make the `python` command available on PATH.

## Manual setup on Windows

Open PowerShell in the project folder:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

Open http://127.0.0.1:8000/. Virtual environment activation is optional because these commands call its Python executable directly.

## Manual setup on macOS / Linux

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python manage.py migrate
.venv/bin/python manage.py seed_demo
.venv/bin/python manage.py runserver 127.0.0.1:8000
```

These are standard Django setup commands; the launch scripts were tested on Windows.

## Demo sign-in accounts

| Username | Role | What to try |
| --- | --- | --- |
| `employee` | Employee — Ananya Rao | Check in/out, request leave, view balances and the team calendar |
| `manager` | Manager — Meera Shah | Review team requests and export monthly reports |
| `hr` | HR administrator — Samir Mehta | Review company requests and use `/admin/` to manage people and policies |

**Password for all demo accounts:** `DaywellDemo!2026`

Other sample employees are `rohan`, `isha`, `arjun`, `tara`, and `dev`. All people and records are fictional. The seed command preserves existing passwords and records and refuses to seed a database containing non-demo accounts.

Demo credentials are for local evaluation only. Use a fresh database and your own accounts for company use.

## Try the complete workflow

1. Sign in as `employee` and check in from office or remotely.
2. Open **My leave → Request leave** and choose future working dates that do not overlap an existing request.
3. Submit the request. Its days are reserved immediately and its status becomes **Pending**.
4. Sign out, then sign in as `manager` and open **Approvals**.
5. Approve the request, or reject it with a review note.
6. Sign back in as `employee` to see the updated status and balance.
7. Cancel a future approved request to return its days to the balance.
8. Check out to complete the attendance record.

## Leave and attendance rules

The following are **demo policy assumptions**, not a statement of any company's actual policy:

- The working week is Monday–Friday. Weekends and configured holidays do not consume leave.
- Only whole-day leave is supported.
- Default yearly allowances are **18 annual**, **10 sick**, and **6 personal** days. HR can override each employee's allowance for each year in the admin.
- Pending requests reserve days. Approval moves them from pending to used; rejection or cancellation releases them.
- Pending and approved requests cannot overlap, even when their leave types differ.
- Leave starts today or later, and can be requested for this year or next year. Cross-year periods require separate requests.
- Employees may cancel pending or approved leave that starts today or later. Leave from an earlier date cannot be cancelled.
- One attendance record per employee per date and one open workday per employee are allowed. Multiple shifts and breaks are outside this version's scope.
- Approved leave blocks check-in. Existing attendance blocks leave covering the recorded date.
- An open workday from a previous date can be checked out; it is not closed automatically. Its duration includes elapsed overnight time.
- Managers review only their assigned reports. HR can review any employee except themselves. Another authorized reviewer is needed for an HR user's own leave.
- Leave days are saved when a request is created. Later holiday changes do not rewrite those saved days. Calendar-based monthly report totals are recalculated from the current holiday calendar.

## HR setup and administration

Sign in as `hr` and open **HR administration**, or visit http://127.0.0.1:8000/admin/.

Use it to create employees, set their work profiles and reporting managers, add holidays, and configure yearly leave allowances. Missing allowance records use the defaults in `portal/services.py`.

For a clean installation, skip `seed_demo` and create your own administrator:

```powershell
.\.venv\Scripts\python.exe manage.py createsuperuser
```

Leave decisions must go through the application's approval workflow. Leave requests and attendance records are read-only in the admin to preserve workflow rules. Attendance correction and a formal audit log are future extensions.

## Project structure

```text
daywell/
├── config/                  # Django settings, root routes, WSGI application
├── portal/
│   ├── models.py            # Employees, holidays, allowances, leave, attendance
│   ├── services.py          # Leave rules, balances, approvals, clock actions
│   ├── views.py             # Authenticated page and form handlers
│   ├── forms.py             # Validated leave form
│   ├── admin.py             # HR administration
│   ├── tests.py             # Permission and workflow tests
│   ├── migrations/          # Versioned database schema
│   ├── templatetags/ui.py   # Shared SVG icon helper
│   └── management/commands/seed_demo.py
├── templates/               # Pages and reusable Django template partials
├── static/                  # CSS, JavaScript, favicon, locally bundled fonts
├── manage.py
├── requirements.txt
├── start.cmd                # Windows entry point
├── start.ps1                # Environment setup and local server launcher
├── PRODUCT.md               # Product scope and assumptions
├── PLAN.md                  # Architecture, intern milestones, acceptance criteria
└── DESIGN.md                # Interface system and design tokens
```

The database (`db.sqlite3`), local development secret (`.secret-key`), virtual environments, and generated caches are excluded from version control.

## Run the tests

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test portal
```

The tests use a separate temporary database. They cover leave calculations, reservations, approval permissions, self-approval, rejection, cancellation, invalid dates, attendance conflicts, database constraints, authentication, CSRF, CSV safety, and page rendering.

After editing model definitions:

```powershell
.\.venv\Scripts\python.exe manage.py makemigrations
.\.venv\Scripts\python.exe manage.py migrate
```

## Configuration

Set environment variables in the same terminal before starting Django:

| Variable | Default | Purpose |
| --- | --- | --- |
| `DAYWELL_TIME_ZONE` | `Asia/Kolkata` | Calendar dates and displayed times |
| `DAYWELL_DB` | `db.sqlite3` in the project | Alternate SQLite database path |
| `DAYWELL_DEBUG` | `1` | Local development mode; set to `0` for deployment |
| `DJANGO_SECRET_KEY` | Generated locally in debug mode | Required when debug is disabled |
| `DJANGO_ALLOWED_HOSTS` | Loopback hosts and Django test host | Comma-separated allowed hosts |

Example using a separate demo database:

```powershell
$env:DAYWELL_DB = Join-Path $PWD 'demo.sqlite3'
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

Stop the local server before copying the SQLite database for a backup. Keep backups protected because the database contains employee records and authentication data.

## Deployment notes

This repository is a working local MVP. Public hosting has not been configured or verified.

Before company deployment, create clean accounts, confirm leave policy and privacy requirements, configure HTTPS and a secret key, disable debug mode, and run `python manage.py check --deploy`. Use a proper WSGI server rather than `runserver`; `config.wsgi:application` is the WSGI entry point. Waitress is included as a Windows-compatible WSGI option. Run `collectstatic` and configure the hosting web server to serve static files. If using an HTTPS reverse proxy, configure Django's trusted proxy handling for that specific infrastructure.

For a larger rollout, migrate to PostgreSQL, add login rate limiting and password reset, and define attendance correction, audit, backup, and retention processes. SQLite is intended for the local intern/demo workload.

## Troubleshooting

| Problem | What to do |
| --- | --- |
| `python` is not recognized | Install Python and ensure it is on PATH. |
| `No module named django` | Use the virtual environment's Python and install `requirements.txt`. |
| `no such table` | Run `manage.py migrate`. |
| Demo sign-in fails | Run `manage.py seed_demo` in a fresh demo database and check the credentials above. |
| Port 8000 is in use | Run `manage.py runserver 127.0.0.1:8001`, then open that address. |
| Styles are missing | Use `runserver` with the default debug mode locally; production requires static-file hosting. |
| Request rejected for insufficient days | Pending leave reserves days; check existing requests and yearly allowances. |
| Cannot check in | Check whether today's attendance already exists, a workday is still open, or approved leave covers today. |

## Font attribution

Manrope and Lora are bundled from the Google Fonts repository under the SIL Open Font License. Their license files are included in `static/fonts/`.
