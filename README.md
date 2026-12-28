# Aircast extension example

A small, complete extension for an [Aircast](https://aircast.one/?utm_source=github&utm_medium=readme&utm_campaign=aircast-extension-example) drone. It reads the flight mode, battery and altitude from the drone and shows them on its own web page. Copy it to start your own.

![The extension's page: armed, flight mode Guided, battery 79%, altitude 10 m](docs/page.png)

No Aircast drone yet? The software is free: flash one SD card for the Raspberry Pi on your drone. **[Get the free setup guide →](https://aircast.one/docs/start/what-you-need?utm_source=github&utm_medium=readme&utm_campaign=aircast-extension-example)**

> Needs drone software newer than v1.0.0. That version is not released yet.

## What an extension is

A program and an `extension.json` that describes it. Any language works, and there is no SDK to install.

| File | What it is |
| --- | --- |
| `extension.json` | The name, how to start the program, and the port of its web page |
| `hello_drone.py` | The program. Python, with no packages to install |
| `icon.svg` | The icon, in one colour. Optional |
| `deploy.py` | Sends the folder to a drone, for while you are working on it |

## Install it

Open the drone in a browser, choose **Extensions**, and paste this link:

```
https://github.com/aircast-one/aircast-extension-example
```

The drone shows what the extension can do and asks before it installs. Then **Open** shows its page, and **Uninstall** removes it.

## Try it without a drone

The program only needs to reach a drone's API, so you can run it on your computer:

```bash
AIRCASTD_API=http://aircast.local python3 hello_drone.py
```

Then open http://localhost:8090. Run the tests with `python3 -m unittest`.

## Make it look like the rest of the drone

The drone has a stylesheet for extensions at `/assets/styles/aircast.css`. `hello_drone.py` reads it from the drone and serves it as `/aircast.css`, so it works offline and follows light and dark mode. On drone software without it, the page still works, but unstyled.

Plain `button`, `input`, `select`, `label` and `table` are styled already. Put the page in `<main>`, and use these for the rest:

| Write | You get |
| --- | --- |
| `<section class="card">` | A panel |
| `<button class="primary">` | The main button of the page |
| `<a class="button">` | A link that looks like a button |
| `<div class="buttons">` | Buttons side by side |
| `<div class="row">` | A label on the left and its control on the right |
| `<input type="checkbox" role="switch">` | An on/off switch |
| `<input aria-invalid="true">` | A field with a mistake in it |
| `<p class="status" data-tone="good">` | One line that says how things are. Tones: `good`, `warning`, `bad` |
| `<dl class="numbers">` | Live numbers, each a `<div>` with a `<dt>` and a `<dd>` |
| `<div class="screen">` | A 16:9 frame for an `img`, `video` or `canvas` |

For your own CSS, use its colours, such as `var(--primary)`, `var(--card)` and `var(--border)`. Your rules always win over the stylesheet.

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

## Make your own

1. Copy this repository to a new folder.
2. In `extension.json`, change `id`, `name`, `author` and `summary`, and pick another `port`. The `id` is your Aircast username or your organization's, then a name: `@jane/hello-drone`. Both are lowercase letters, digits and dashes.
3. Write your program and put the command that starts it in `run`.
4. Try it on a drone. No SSH is needed:

   ```bash
   python3 deploy.py aircast.local
   ```

   It installs without asking, and says if the program runs or what it printed when it crashed. Run it again after each change.

## What it may use

An extension runs as its own user, never root, and gets only what `extension.json` asks for:

| Ask for | To |
| --- | --- |
| `"port": 8090` | Show a web page, and use the local network and the drone's API |
| `"permissions": ["camera"]` | Use the cameras |
| `"permissions": ["serial"]` | Use the serial ports |
| `"permissions": ["pins"]` | Use GPIO, I2C and SPI |
| `"permissions": ["drone"]` | Use the drone's API without a web page |
| `"permissions": ["network"]` | Use the internet |
| `"packages": ["python3-numpy"]` | Install Debian packages with it. The drone has to be online |

## Aircast's own package

`nfpm.yaml` and `debian/` build this example as Aircast's own Debian package, `aircast-hello-drone`. You don't need them in your copy, so delete them. Both use port 8090, so uninstall one before you install the other.

## Good to know

- Programs that are built, such as Go or Rust, have to be built for 64-bit ARM Linux.
- Settings go in the folder named by `STATE_DIRECTORY`. They stay when you update, and go when you uninstall. Every other folder is read-only.
- For everything your program printed, run `journalctl -u ext-jane.hello-drone` on the drone. The service is named after the `id`, with a dot between its two parts.
- An extension that can reach the drone's API can also control the drone, so install only the ones you trust.

## Share it

Put it in a GitHub repository, with `extension.json` at the top, and give people the link.

- If it has to be built first, attach a zip with the built program to a release. The link then installs the newest release.
- A private repository works too. The drone asks for an access token.
- To update, raise `version` and paste the link again.
