# Validation record

Validated on 23 November 2026 using Windows, Python 3.11.9, and Django 5.2.19.

## Automated workflow checks

`python manage.py test portal` — **18 tests passed** in the final functional run.

Coverage includes working-day and holiday calculations; pending-day reservation; approval without double deduction; overlapping and excessive leave; required rejection notes; cancellation; reviewer scope; self-approval; repeated review; invalid dates; check-in/out and duplicates; attendance/leave conflicts; database checkout constraints; page rendering across employee/manager/HR roles; authentication and CSRF; access to another person's leave; complete request/approval/cancellation via Django views; safe scoped CSV export; invalid month filters; and keeping reasons out of the shared calendar.

Additional checks:

- `python manage.py check` — no issues.
- `python manage.py makemigrations --check --dry-run` — no model changes missing migrations.
- `node --check static/app.js` — valid JavaScript syntax.
- PowerShell parser check for `start.ps1` — no syntax errors.
- Fresh database migration and demo seeding — successful.
- Login page HTTP response — 200.

## Browser workflow checks

Verified the running Django application in the in-app browser:

- Employee and manager sign-in and POST sign-out.
- Attendance open-state display and duplicate check-in rejection.
- Mobile navigation opens and exposes the expected routes.
- Leave form estimates two working days for 30 November–1 December 2026.
- Submission creates a pending request and reserves two days.
- Manager approval updates the request and queue, with a review note.
- Team calendar displays approved leave without private reasons.
- Monthly report renders recorded attendance, open shifts, and approved leave.
- No browser console errors were returned for the inspected tab.

Visual review covered overview at 1440px, 390px, and the actual-user 1280px viewport, plus mobile leave form, desktop/mobile approval queue, calendar, login, and reports. The mobile document width matched its viewport; tables, calendar, and weekly strip use contained horizontal scrolling where needed.

## Independent design review

A fresh reviewer inspected the saved captures against PRODUCT.md, the direction contract, and the craft floor. Final disposition: **ship**, including an additional pass at 1280×720. A floating skip-link capture issue was corrected with clipped-until-focus hiding, then recaptured and accepted. No material visual findings remained within the inspected scope.

The mechanical design detector ran once. Its sole warning reported a flat type hierarchy on the login template because the tool could not resolve Django's static stylesheet tag. The rendered capture and CSS showed the intended Lora heading scale and Manrope body/control type; the independent reviewer accepted that hierarchy. No raster illustration or photographic asset is shipped.

## Limits of verification

This is local MVP validation, not a production security audit or load test. Public hosting, HTTPS infrastructure, external HR systems, payroll, biometrics, email delivery, and production account recovery were not configured or tested. macOS/Linux commands are documented but were not executed on those operating systems. Screenshots and the development database are local review/demo artifacts and are excluded from the source repository.
