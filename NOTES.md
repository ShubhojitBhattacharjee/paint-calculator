# Testing Notes

## Bugs Fixed

**Wrong surface area formula** (`calculate_feet` in `api.py`) — the code was doing `L * W * H` (volume) instead of `((L*2) + (W*2)) * H`. The correct formula is in the footer and in the function's own docstring, so it was clearly unintentional. A 10×10×8 room was returning 800 instead of 320.

**Rounding direction** (`calculate_gallons_required`) — used `math.floor` but the footer says "rounded up" and you can't buy a fraction of a gallon, so changed to `math.ceil`.

**Coverage constant mismatch** — code divided by 350 but the footer says 1 gallon covers 400 sq ft. Changed to 400.

**Bad config import** (`__init__.py`) — `from_object('config')` fails because the config file is inside the package. Changed to `'paint_calculator.config'`.

**5-second timeout in `result-injector.js`** — `setTimeout(..., 5000)` fired the API call blindly 5 seconds after page load. Changed to trigger on `show.bs.modal` so it runs when the user actually opens the modal. This also removed the need for arbitrary sleeps in the E2E tests.

---

## Notes on Writing the Tests

The E2E fixture uses `sys.executable` to start Flask rather than a hardcoded `python` or `python3` — macOS doesn't have a `python` binary and the path changes depending on the virtualenv, so this is the safest way to do it.

For the modal tests, `wait_for_selector` with `:not(:empty)` waits for the AJAX response to land without needing an arbitrary sleep. The DOM rows are rendered server-side so the elements exist immediately; we just need to wait for text to appear in them.

Unit tests run in CI on every commit (~50ms, no server needed). The Playwright suite is slower (~10s) and needs the browser installed, so it's better suited as a pre-merge or nightly check.
