# Last Ferry

From this directory after bootstrap, use Bash with a fresh save directory.
The test and game share the same build output, so build the game last.

```bash
set -eo pipefail
ORION_SAVES="$(mktemp -d)" ../../dist/orbit.exe run check.or | grep -Fx 'PASS ferry'
../../dist/orbit.exe build relay.or
./build/relay_cli.exe
```

Accept the delivery and take the parcel to the ferry for one stamp.
The headless check uses UI press events and 1/60-second turns. Collect
must run before Deliver to finish that turn. It checks reversed order,
idle and premature actions, duplicates, replay and resuming a saved job.
The windowed game starts fresh. Startup was checked under Xvfb only.
