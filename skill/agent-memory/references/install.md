# Installing Obsidian and its CLI

Use this only when the check in SKILL.md "First use" finds no working official CLI. You, the agent, do every step that a command can do. The user only:

- says yes before you download or install anything;
- enters an administrator password when the system asks for one (never type it for them);
- turns on one setting in Obsidian, because no official command does that.

Download only what https://obsidian.md/download links to; the files are hosted at `github.com/obsidianmd/obsidian-releases`. Package managers are not listed there, so do not use them unless the user asks. Sources: https://obsidian.md/download, https://obsidian.md/help/install and https://obsidian.md/help/cli.

## 1. Find out what is missing

```bash
command -v obsidian
obsidian version
```

- **Working:** the official CLI prints the app version and the installer version, like `1.15.1 (installer 1.13.7)`. The installer version must be 1.12.7 or later. In-app updates do not raise it; installing the current download does.
- **`command not found`:** the CLI is not registered. Check whether the app exists: on macOS, `ls -d /Applications/Obsidian.app`; elsewhere, ask the user. If it exists, go to step 4; if not, start at step 2.
- **Any other output:** this is not the official CLI. Stop and tell the user.
- **On Linux,** the CLI lives at `~/.local/bin/obsidian`. A package may also put the app itself on `PATH` as `obsidian`; if `command -v obsidian` points anywhere else, ask the user before running it.

Tell the user in one or two sentences what is missing and what you will do, and wait for a yes.

## 2. Find the current release

```bash
curl -fsSL https://api.github.com/repos/obsidianmd/obsidian-releases/releases/latest | grep browser_download_url
```

Pick the file for the user's system: `.dmg` for macOS, `.exe` for Windows, `.AppImage` (or `-arm64.AppImage`) for Linux.

## 3. Install the app

**macOS.** The official step is to open the `.dmg` and drag Obsidian to Applications. Do the same from a shell:

```bash
curl -fL -o "$TMPDIR/Obsidian.dmg" "<.dmg url>"
hdiutil attach "$TMPDIR/Obsidian.dmg" -nobrowse -mountpoint "$TMPDIR/obsidian-dmg"
cp -R "$TMPDIR/obsidian-dmg/Obsidian.app" /Applications/
hdiutil detach "$TMPDIR/obsidian-dmg"
rm "$TMPDIR/Obsidian.dmg"
open -a Obsidian
```

**Windows.** Download the `.exe` into the user's temporary folder and start it. The user clicks through the installer window that opens.

**Linux.** Use the AppImage; it needs no administrator rights:

```bash
curl -fL -o "$HOME/Applications/Obsidian.AppImage" --create-dirs "<.AppImage url>"
chmod u+x "$HOME/Applications/Obsidian.AppImage"
"$HOME/Applications/Obsidian.AppImage" &
```

If it does not start, the official help runs it with `--no-sandbox`; ask the user before doing that. Use a `.deb`, Snap or Flatpak only if the user asks for one.

## 4. Turn on the CLI

Open Obsidian (`open -a Obsidian` on macOS) and ask the user to:

1. Open **Settings → General**.
2. Turn on **Command line interface** and follow the prompt to register it.

Registering puts the CLI on `PATH`:

- **macOS:** creates the symlink `/usr/local/bin/obsidian`; the system asks the user for an administrator password.
- **Windows:** adds Obsidian to the user's `PATH`.
- **Linux:** copies the CLI to `~/.local/bin/obsidian`.

If the setting is on but registration did not happen, do it yourself with the official manual step:

- **macOS:** `sudo ln -sf /Applications/Obsidian.app/Contents/MacOS/obsidian-cli /usr/local/bin/obsidian`. The password is the user's; if your runtime cannot pass a password prompt to them, give them this exact command to run.
- **Linux:** copy `obsidian-cli` from the folder the app runs from to `~/.local/bin/obsidian`, then `chmod 755 ~/.local/bin/obsidian`. Make sure `~/.local/bin` is on `PATH`.

After updating from an old installer, the setting must be turned off and on again so registration runs again.

## 5. Confirm

Re-run step 1 in a new shell; Windows needs a new terminal for the `PATH` change. Per the official help, the CLI needs the app and the first command launches it if it is not running. Then continue with SKILL.md "First use".
