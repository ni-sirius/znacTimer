<p align="center">
  <img src="znactime/ui/qt/assets/app_icon.png" width="112" alt="znacTime icon">
</p>

<h1 align="center">znacTime</h1>

<p align="center">
  A focused, local-first desktop time tracker for workdays, breaks, overtime,
  and reliable monthly records.
</p>

<p align="center">
  <img alt="Version" src="https://img.shields.io/github/v/release/ni-sirius/znacTimer?display_name=tag&sort=semver">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.12-3776ab?logo=python&logoColor=white">
  <img alt="PySide6 and QML" src="https://img.shields.io/badge/UI-PySide6%20%2F%20QML-41cd52?logo=qt&logoColor=white">
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-146c43"></a>
</p>

![znacTime dashboard](../../docs/images/dashboard.png)

This is `znacpy`, the Python implementation in the [znacTime repository](../../README.md).
Run the commands below from `projects/znacpy` unless stated otherwise. In VS Code,
open this directory as the project folder to use its interpreter and test settings.

The desktop interface now uses **Qt Quick/QML** on both Windows and macOS.
Python continues to own time calculations, validation, and SQLite persistence;
existing databases and preferences use the same locations and need no conversion.
The screenshots use synthetic data in the QML interface.

The migration plan and acceptance checks are in
[QML migration plan](../../docs/qml-migration-plan.md). Main-window components live
in `znactime/ui/quick/qml`, application actions in `ui/quick/controller.py`, and
QML model roles in `ui/quick/model.py`. The model reuses the established editing
and concurrency logic in `ui/qt/model.py`. Startup database setup and recovery
still use the existing native Qt dialogs. The previous Widgets frontend remains
in the source tree for regression comparison; normal launches use QML.

`Surface.qml` centralizes shared translucent surfaces. These are QML surfaces;
Apple's native Liquid Glass requires a separately tested macOS integration.

## Why znacTime?

znacTime keeps time tracking close to the actual workday. Start, pause, resume,
and stop from one compact control bar while the monthly view calculates daily
overtime, running balance, calendar weeks, and carry-over automatically.

- **Local-first:** SQLite is the authoritative data store on your computer;
  CSV and PDF are explicit export formats.
- **Fast daily controls:** start, pause, resume, and finish a workday without
  navigating away from the month.
- **Flexible breaks:** record a duration or multiple interruption intervals,
  including an active pause that has not ended yet.
- **Expected finish time:** see a non-persisted projected end time based on the
  configured workday duration and recorded breaks.
- **Clear status at a glance:** weekends, special days, missing entries, today,
  and future workdays have distinct visual states.
- **Overtime that carries forward:** daily overtime rolls into the monthly
  balance. Carry-over comes only from the immediately previous calendar month when it
  is closed; an open or missing previous month contributes zero.
- **Safe monthly close:** archive a month as read-only, add a visible closed
  state, and generate a PDF summary.
- **Comfortable UI:** system, light, and dark themes; adjustable startup sizing;
  keyboard copy and paste; smooth table navigation.

## Main workflows

### Track the day as it happens

The bottom workday bar reflects the current session. A running interruption is
written to the table immediately, so the UI and stored record stay aligned.
The End column can show a purple outlined expected finish time until the real end is
entered.

On Windows, left-click the znacTime icon in the taskbar notification area.
On macOS, click the clock icon in the menu bar. The compact player shows
today's worked time, start and end, day type, and workday buttons, including
when the main window is minimized or showing a different month. Click the
day type to edit it and press Enter to save. The player follows the work
schedule's expected-finish setting. Click outside it or press Escape to dismiss.

Closing the main window keeps tracking active in the tray. Click the macOS
Dock icon or launch the Windows shortcut again to restore the window.
You can also click the name or icon in the player, or right-click the tray
icon and choose **Open znacTime**. Choose **Exit** from that menu to quit.

### Edit time and interruptions

Click a Special day, Start, or End badge to edit it; Enter saves and Escape cancels.
Click an interruption period to edit its start and end inline, or click its plus
button to add a period. Tab switches between the two time fields. Ctrl+Enter in
the Interruption column opens the duration and full-text editor. Multiple intervals
remain separate, their durations are totaled automatically, and incomplete pauses
are clearly represented. Shift-click selects a range; the standard copy/paste
shortcuts transfer tab-separated cells. The day badge in the workday bar edits
today's Special day value.

Tab cycles through Year, Month, Today, This Month, and the table's current-day
row: Date, Special day, Start, End, each pause, then the pause-add button. It then
visits the footer's day badge, Start/Pause/Resume, and Stop before returning to
Year. Shift+Tab reverses that order; unavailable controls are skipped. Arrow keys
move between table rows and badges without opening editors. After navigating to
another row, Tab or Shift+Tab returns to today's Special day badge. Other viewed
months use their first row instead of today. Inside a pause editor, Tab moves
from start to end, then saves and leaves; Shift+Tab reverses that path.

![Inline interruption editor](../../docs/images/interruption-editor.png)

### Review and close a month

Click the **This Month** overtime button or use **Approvals > Close Month** to
finalize a month. Its lock icon shows whether the month is open or closed. Click
the locked button or use **Approvals > Reopen Month** to reopen it for corrections;
both actions ask for confirmation.

The app also offers to close the month after you enter an End time on its last
calendar day, even if other days are unfinished, or complete its final unfinished
workday. Accepting this suggestion opens the usual close confirmation, which
explains how any remaining empty days are handled.

Closed months are intentionally non-editable. Badge-like inputs become plain
colored text, the table uses an archive background, the header shows a closed
indicator, and the month remains available for review.

![Closed month in read-only mode](../../docs/images/closed-month.png)

## Getting started

### Requirements

- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- CPython 3.12 (installed automatically by uv when needed)
- 64-bit Windows or macOS 14 or later on Apple silicon

### Install and run

```powershell
git clone https://github.com/ni-sirius/znacTimer.git
cd znacTimer/projects/znacpy

uv sync --locked
uv run znactime
```

uv manages `.venv` and the exact interpreter selected by `.python-version`; activation is
not required. `pyproject.toml` is the only hand-edited source of Python dependencies. The
committed `uv.lock` fixes the complete Windows x64 and macOS arm64 resolution, including
hashes. Dependency updates must change the project metadata and regenerate the lock
together.

You can also launch the application with:

```powershell
uv run python tracker.py
```

On Windows, the local convenience scripts use the project `.venv` directly:

```cmd
scripts\run_dev.cmd
scripts\run_dev.cmd --production
scripts\build_windows.cmd
scripts\build_windows.cmd --run
scripts\build_windows.cmd --release
scripts\build_windows.cmd --release --run
```

`--release` additionally creates the unsigned Windows Setup, checksum, and release
manifest in `dist/release`. `--run` starts the completed application bundle after a
successful build; it never runs the installer.

On macOS Apple silicon, use the matching local scripts:

Native builds require full Xcode 26 or newer to compile the Icon Composer artwork.
Select that installation with `DEVELOPER_DIR` or `xcode-select` before building.
CI uses macOS 26 with Xcode 26.3 pinned because the Icon Composer asset compiler
crashed on the macOS 15 runner with missing system framework symbols.

```bash
./scripts/run_dev.sh
./scripts/run_dev.sh --production
./scripts/build_macos.sh
./scripts/build_macos.sh --run
./scripts/build_macos.sh --release
./scripts/build_macos.sh --release --run
```

On both platforms, closing the main window exits a `run_dev` session. Pass
`--production` to keep tracking in the tray after closing the window, as in the
packaged app. Right-click the tray or menu bar icon and choose **Exit** to quit.

Without `--release`, the build script creates only the `.app`. `--release` additionally
creates the ad-hoc-signed DMG, checksum, and release manifest. `--run` opens the `.app`,
never the DMG.

The root monorepo workflow `.github/workflows/znacpy-ci.yml` runs the same local build
entry points on Windows x64 and macOS arm64. It runs for relevant pull requests targeting
`main`, after relevant changes are pushed to `main`, or through a manual GitHub Actions
dispatch. Each run produces verified unsigned candidate artifacts with smoke reports.
Pull-request runs build and smoke-test both packages without uploading them; push and
manual runs upload the candidate artifacts for download.

## Data and privacy

znacTime does not require an account or cloud service. Its authoritative
`znactime.db` SQLite database lives in the operating system's application-local
data directory. On first launch, choose either a new empty database or a
non-destructive import of the legacy `data/<year>/*.csv` tree. The importer
validates all recognized files before committing and never modifies the source files.

If first-launch creation or import is interrupted before the staging database becomes
active, the next launch validates it without modification. A complete staging database
can finish setup; an incomplete one can be copied with all SQLite sidecars into a
timestamped recovery folder before setup restarts. Exiting the recovery dialog leaves the
staging files byte-for-byte unchanged, and no recovery action automatically deletes user
data or legacy CSV sources.

When an older database needs upgrading, startup asks before making changes. The
**Database upgrade required** dialog shows the current and required database versions
and warns that the upgrade cannot be undone in the app. **Exit application** is the
default; cancelling leaves the database unchanged. Choose **Upgrade database** to proceed.

If a forward schema upgrade fails, znacTime offers **Recover database** instead of leaving
the user to manipulate files. Recovery verifies and atomically restores the pre-upgrade
copy, runs the normal forward migration again, validates and reopens the upgraded database,
and then continues application startup. A recovery marker lets an interrupted recovery
resume on the next launch after upgrade confirmation. The recovery copy and marker are removed only
after the current-schema database validates successfully.

If the database was created by a newer app, startup shows **Database needs a newer
app** with the database version and the version this app supports. Exit and update
znacTime to keep using the existing records, or choose **Back up and create new
database...** to start fresh. Choose a backup destination and confirm the reset;
znacTime verifies the full SQLite backup before replacing the active database with
an empty one. Existing records remain in the backup, which still needs a compatible
newer app to open. Cancelling or a backup failure leaves the existing database in place.

Only one znacTime process may use a database at a time. On Windows, a second
launch asks the running instance for that database to show its window. If the
running instance cannot receive the request, an **already running** dialog
lets you close the second process.
The operating-system lock is released automatically when the running process exits or
crashes.

Month status, immutable closed-month results, work schedules, per-day work
limits, clocks, and breaks are stored transactionally in the same database. The timer
pane has no independent state: it derives its state from today's table row and writes
back to that row. Use **Data > Export Month CSV** or **Export PDF** for portable
outputs; exports are not read back as live application state.

Past and current months can be closed independently, even when earlier months are
still open. Carry-over is taken only from the immediately previous calendar month when
it is closed; an open or missing previous month contributes zero. Closing freezes that
month's calculated balances. If the allowed carry-over later changes, an affected closed
successor shows a carry-over discontinuity; its saved results are preserved until
explicitly reopened. Future months and incomplete or
invalid work entries still cannot be closed. After confirmation, existing databases upgrade
to schema v7 with a verified recovery backup before replacing the month-close trigger.

New CSV exports use schema v3. Free-text special-day values that could be interpreted as
spreadsheet formulas are prefixed with a reversible apostrophe escape. znacTime removes
that escape when a v3 file is imported, so its own export/import round trip preserves the
exact text. Existing unversioned, v1, and v2 source files are never rewritten. Imported
clock and break inputs that could not pass the current month-close rules are normalized;
derived overtime, running balances, and closing balances are then recalculated through
the ordinary close path.

Legacy import recognizes only `<root>/<YYYY>/<YYYY>_tmp_<MM>.csv` and matching
`closed_<MM>.flag` files. Symlinks and Windows junctions are rejected. An import is
limited to 2,400 recognized files, 1 MiB per CSV, 64 MiB total, 400 rows per CSV, and
64 KiB per row. Inspection, import, validation, and backup run in cancellable background
workers so the desktop interface remains responsive. Every committed import creates a
private UTF-8 report under `import-logs/` beside the database. The completion dialog links
to this report, which lists the source fingerprint, outcome, warnings, and every applied
normalization. If the report cannot be created, the database import is rolled back.

Use **Data > Back Up Database** to create a verified SQLite backup of the full
working history. A normal filesystem copy of `znactime.db` should only be made
while znacTime is closed. Keep the original legacy `data/` directory until the
imported records have been reviewed.

CSV, PDF, database backup, and setup promotion publish complete staged files atomically.
On POSIX systems znacTime also attempts to sync the containing directory after the rename
or link operation. Some filesystems do not support directory syncing, and Python on Windows
does not expose the equivalent guarantee; in those cases publication remains atomic but
power-loss durability follows the filesystem and operating system.

## Settings

Use the **Settings** menu to configure:

- system, light, or dark appearance;
- startup window dimensions and automatic month-height fitting;
- expected workday duration;
- whether projected end times are shown.

### Theme colors

The complete color schemes live in `znactime/ui/qt/themes/light.json` and
`znactime/ui/qt/themes/dark.json`. Both files expose the same properties and
are loaded when the application starts. Within each theme, change `primary`
once to update the shared accent used by controls, focus states, and badges.
Other shared values are defined under `tokens` and reused with references such
as `@tokens.panel_surface`. System appearance automatically selects the light
or dark file.

## Development

The application separates its calculation, storage, and UI layers:

```text
znactime/
├── core/        # time calculations, calendar logic, and semantic models
├── storage/     # SQLite repository, legacy import, and explicit exports
├── ui/quick/    # QML desktop interface, controller, and model adapter
└── ui/qt/       # shared model/theme, startup recovery, and legacy Widgets UI
```

See the [SQLite database dictionary](../../docs/DATABASE_SCHEMA.md) for the purpose of every
table and column, identity/revision rules, and the CSV merge conflict policy.

Run the complete test suite with:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Before creating a znacpy source or release archive, verify that tracked files under
`projects/znacpy/` belong to the reviewed source allowlist:

```powershell
.\.venv\Scripts\python.exe ..\..\scripts\check_release_tree.py
```

The repository ignores the local legacy `data/` tree, SQLite databases and journals,
first-launch/runtime lock files, and conventional backup/export directories. The release
check scans only `projects/znacpy/` and fails if such data is force-added or another
unreviewed artifact type enters that project's Git index. To check pending moves and
new source files before staging, add `--working-tree` to the release-check command.

After importing legacy CSV files, verify the current Qt AppData database against
the `data` folder with:

```powershell
.\.venv\Scripts\python.exe scripts\verify_legacy_import.py
```

The verifier opens SQLite read-only, checks the recorded source manifest,
database integrity, every CSV-representable day field and break, month balances,
and immutable closed-month results. Use `--database PATH` for a non-default
database. Exit code `0` means exact parity, `1` means a structural/import error,
and `2` means the import is complete but current SQLite values differ from CSV.

Regenerate the README screenshots with:

```powershell
.\.venv\Scripts\python.exe scripts\generate_readme_screenshots.py
```

The screenshot generator uses a temporary database, isolated settings, and the
offscreen software renderer. It never loads or changes personal time records.

## License

znacTime is available under the [MIT License](../../LICENSE). Qt for Python/PySide6
and other dependencies retain their own licenses; see
[Third-party notices](THIRD_PARTY_NOTICES.md).

## Author and contact

- Website: [znac.org](https://znac.org)
- Email: [znacompany@gmail.com](mailto:znacompany@gmail.com)
