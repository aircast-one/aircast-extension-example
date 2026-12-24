# Aircast extension example

A small, complete extension for an [Aircast](https://aircast.one) drone. It reads the flight mode, battery and altitude from the drone and shows them on its own web page. Copy it to start your own.

> Needs drone software newer than v1.0.0. That version is not released yet.

## What an extension is

A normal Linux service, plus one file that describes it. Any language works, and there is no SDK to install.

| File | What it is |
| --- | --- |
| `hello_drone.py` | The program. Python, with no packages to install |
| `hello-drone.service` | Tells Linux to start it, and to restart it if it crashes |
| `hello-drone.json` | The manifest: name, icon, description, and the port of its web page |
| `build.sh` | Puts the three into one Debian package |

The manifest and the service must have the same name: `hello-drone.json` describes `hello-drone.service`.

## Try it

On the drone, over SSH:

```bash
git clone https://github.com/aircast-one/aircast-extension-example
cd aircast-extension-example
./build.sh
sudo apt install ./dist/hello-drone_0.1.0_all.deb
```

Open the drone in a browser and choose **Extensions**. Hello drone is in the list, and **Open** shows its page.

To remove it, press **Uninstall** there, or run `sudo apt purge hello-drone`.

## Try it without a drone

The program only needs to reach a drone's API, so you can run it on your computer:

```bash
AIRCASTD_API=http://aircast.local python3 hello_drone.py
```

Then open http://localhost:8090. Run the tests with `python3 -m unittest`.

## Read more from the drone

`hello_drone.py` calls one address: `http://127.0.0.1/api/v1/vehicle`.

```json
{
  "live": true, "armed": true, "mode": "Guided",
  "batteryPct": 94, "voltageV": 16.8,
  "lat": -35.3627384, "lon": 149.1652373, "altM": 18.489, "groundMS": 10.06
}
```

- `altM` is metres above home, and `groundMS` is ground speed in metres per second.
- A number the drone does not know is left out, so check that it is there before you use it.
- `live` is false when the flight controller has gone silent. The numbers are left out then too.

Every address the drone offers is listed at `http://<your drone>/api/v1/openapi.json`. Cameras, network, telemetry and settings are there too.

## Make it yours

1. Rename `hello-drone` everywhere: the three files, the paths in the service file, and `id` in `build.sh`. Use lowercase letters, digits and dashes.
2. Pick a free port, and change it in the program and in the manifest.
3. Fill in the manifest. Only the service is required, so you can leave out any line. The icon is an SVG in one colour.
4. Put your name in the `Maintainer` line of `build.sh`.
5. For a new version, run `./build.sh 0.2.0` and install the new package over the old one.

## Good to know

- `DynamicUser=yes` runs the program as a user with no special rights. Keep it unless your hardware needs more.
- Aircast does not limit what an extension can do, so install only the ones you trust.
- If it keeps crashing, the Extensions page shows the last line it printed. For the rest, run `journalctl -u hello-drone`.
- A factory reset removes it.

## Share it

Send people the package file, and they install it with `apt`. The store on the drone has only packages published by Aircast.
