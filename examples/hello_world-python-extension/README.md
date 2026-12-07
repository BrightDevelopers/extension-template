# Hello World: Python, Django and SQLite extension

The smallest working BrightSign OS extension that runs a Python web application with a SQLite database. It is the container: a bundled Python runtime, Django, a persistent database, auto-start at boot and a build that produces an installable package. The application is deliberately trivial. Replace it with yours.

It mirrors `hello_world-java-extension`: the same HTTP interface on port 8080 returning JSON.

```
curl http://<player-ip>:8080/
{"message": "Hello from BrightSign!", "uptime_seconds": 29, "boot_count": 4,
 "python_version": "3.12.16", "sqlite_version": "3.54.1"}
```

`boot_count` is read from SQLite. The app writes one row each time the extension starts, so the count going up across reboots shows the database persists.

## What is in the box

| Path | Purpose |
|---|---|
| `bsext_init` | The extension's entry point. The OS calls `bsext_init start` at boot. Also supports `stop`, `restart`, `status` and `run` (foreground, for debugging). |
| `app/` | The Django project. `hello_site/` holds the settings and URLs, `hello/` is the example app (one model, one view, one management command). |
| `requirements.txt` | Python dependencies. Pure-Python packages install as-is. |
| `Makefile` | Downloads Python, installs dependencies, builds the squashfs package. |

At build time the Makefile bundles:

- **CPython 3.12 for aarch64**, from python-build-standalone. The player has no system Python. This build carries its own SQLite.
- **Django 5.2 LTS** (pure Python), installed into `site-packages/` inside the package.

The player's own SQLite library is older than Django 5.2 supports, so do not rely on it. Use the bundled one.

## Where your code goes

- Put your application in `app/`. Add your Django apps next to `hello/` and list them in `INSTALLED_APPS` in `app/hello_site/settings.py`.
- Add pure-Python dependencies to `requirements.txt`.
- Native code (for example a compiled library) must be built for the player and placed in the package. It is tied to the BrightSignOS version it was built for. See `time_publisher-cpp-extension` for the SDK build.
- Rename the extension before you ship it (see "Naming" below).

## Build

Run inside the workshop dev container, or any Linux environment with `python3` (3.10 or newer, with SQLite 3.31 or newer), `curl`, `squashfs-tools`, `lvm2` and `zip`:

```
make test-local    # run the app on this machine and check the endpoint
make package       # build the package: ../hello_python-<timestamp>.zip
```

With Docker, from the `extension-template` repository root:

```
docker run --rm -v "$PWD:/workspace" -w /workspace/examples/hello_world-python-extension \
  ghcr.io/brightdevelopers/bs-extension-workshop-devenv:latest make package
```

The package contains `ext_hello_python.squashfs` (about 55 MB) and a self-verifying installer script.

## Install on a development player

The player must be set up for development (secure boot disabled). See `docs/Un-Secure-Player.md` and `docs/Serial-Connection.md` in this repository.

1. Copy the zip to the player. If it has an SD card, use `scp` to `/storage/sd/`. Without one, serve the zip from your computer and fetch it from the player's root shell with `curl -o hello.zip http://<your-ip>:<port>/hello.zip` into `/usr/local`.
2. Open an SSH session as `brightsign`, press Ctrl-C then Enter, type `exit` (BrightSign shell), then `exit` again to reach the root shell (`#`).
3. Install:
   ```
   cd /usr/local
   unzip -o hello.zip
   sh ./ext_hello_python_install-lvm.sh
   ```
   Look for `Renamed "tmp_hello_python" to "ext_hello_python"`. A `VERIFY FAILURE` means the copy was corrupted, so fetch it again.
4. **Reboot with `reboot`.** Do not use `exit`: on a development player it only restarts the BrightSign application, and the extension volume is mounted and started only at a real boot.

After about a minute the endpoint answers on port 8080.

### Useful commands (root shell)

```
/var/volatile/bsext/ext_hello_python/bsext_init status
/var/volatile/bsext/ext_hello_python/bsext_init stop
/var/volatile/bsext/ext_hello_python/bsext_init start
/var/volatile/bsext/ext_hello_python/bsext_init run     # foreground, shows errors
cat /tmp/ext_hello_python.log                          # output of the background run
```

To uninstall, run `/var/volatile/bsext/ext_hello_python/uninstall.sh` (the packager bundles it), then `reboot`.

## Configuration

Set in `bsext_init`:

| Setting | Default | Notes |
|---|---|---|
| `HELLO_PORT` | `8080` | Port 8080 is also used by the player's factory setup page on a new, unconfigured player. Choose another port for a real extension. |
| `HELLO_DB_DIR` | `/storage/flash/ext_hello_python` | Where the SQLite file lives. See below. |

## Storage

- The extension itself is mounted **read-only** at `/var/volatile/bsext/ext_hello_python/`. Nothing can be written there, so `PYTHONDONTWRITEBYTECODE` is set.
- The database goes on the player's internal flash, `/storage/flash` (about 738 MB). It is persistent across reboots and is mounted `noexec`, which is fine for data. Store large or frequently written data on a microSD card if the player has one.
- Flash is finite. Avoid writing on every request. This example writes one row per start, not per call. Batch frequent writes.

## Things to know before building on this

- **Development server.** `bsext_init` runs Django's `runserver` for simplicity. For production use a proper WSGI server (for example waitress or gunicorn) instead. The packaging and lifecycle stay the same.
- **OS versions.** The bundled Python and Django are portable, but this example has been tested only on BrightSignOS 10.0 (glibc 2.39). Any native code you add (for example a compiled library) makes the extension **versioned**: build it with the SDK for the OS version you target, and rebuild it when the OS changes. A static library is the most portable choice.
- **Naming.** `DAEMON_NAME` in `bsext_init` (and the `EXTENSION_NAME` in the `Makefile`) must be unique across all BrightSign partners if you plan to submit for signing. Use an organisation-specific prefix, such as `acme_hub`, not `hello_python`.
- **Signing.** An unsigned package runs only on development players. For production players BrightSign signs the extension and returns a `.bsfw` file.
- **No system tools.** The player runs BusyBox, so `bsext_init` must stay POSIX `sh`. There is no `pgrep` or `pkill`; the script uses a pidfile and `start-stop-daemon`.
- **Security.** The example listens on all interfaces without authentication or TLS. Decide what your extension should expose before you deploy it anywhere other than a bench.
