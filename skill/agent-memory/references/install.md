# Installing Obsidian and its CLI

Use this only when the check in SKILL.md "First use" finds no working official CLI.

- Ask first. Say what is missing and what you would install, and install only after a clear yes.
- Download only what https://obsidian.md/download links to; the files are hosted at `github.com/obsidianmd/obsidian-releases`. Package managers are not listed there, so do not use them unless the user asks.
- Never type an administrator password or approve a system dialog for the user. Steps that need one are the user's.

Source: https://obsidian.md/download, https://obsidian.md/help/install and https://obsidian.md/help/cli.

## Check

```bash
command -v obsidian
obsidian version
```

- **Working:** the official CLI prints the app version and the installer version, like `1.15.1 (installer 1.13.7)`. The installer version must be 1.12.7 or later. In-app updates do not raise it; installing the current download does.
- **`command not found`:** the CLI is not registered. If the app is already installed (on macOS, `/Applications/Obsidian.app` exists), skip to "Enable the CLI". Otherwise install the app first.
- **Any other output:** this is not the official CLI. Stop and tell the user.
- **On Linux,** the CLI lives at `~/.local/bin/obsidian`. A package may also put the app itself on `PATH` as `obsidian`; if `command -v obsidian` points anywhere else, ask the user before running it.

## Find the current release

```bash
curl -fsSL https://api.github.com/repos/obsidianmd/obsidian-releases/releases/latest | grep browser_download_url
```

Pick the file for the user's system: `.dmg` for macOS, `.exe` for Windows, `.AppImage` (or `-arm64.AppImage`) or `.deb` for Linux.

## Install the app

**macOS.** The official step is to open the `.dmg` and drag Obsidian to Applications. The same from a shell:

```bash
curl -fL -o "$TMPDIR/Obsidian.dmg" "<.dmg url>"
hdiutil attach "$TMPDIR/Obsidian.dmg" -nobrowse -mountpoint "$TMPDIR/obsidian-dmg"
cp -R "$TMPDIR/obsidian-dmg/Obsidian.app" /Applications/
hdiutil detach "$TMPDIR/obsidian-dmg"
rm "$TMPDIR/Obsidian.dmg"
open -a Obsidian
```

**Windows.** Download the `.exe`, start it, and let the user follow the installer's prompts.

**Linux.** The AppImage needs no administrator rights:

```bash
curl -fL -o "$HOME/Applications/Obsidian.AppImage" --create-dirs "<.AppImage url>"
chmod u+x "$HOME/Applications/Obsidian.AppImage"
"$HOME/Applications/Obsidian.AppImage"
```

If it does not start, the official help runs it with `--no-sandbox`; ask the user before doing that. A `.deb`, Snap or Flatpak install needs administrator rights or a store, so leave it to the user with the links from the download page.

## Enable the CLI

This is a setting in the app, so the user does it:

1. Open Obsidian, then **Settings → General**.
2. Turn on **Command line interface** and follow the prompt to register it.

What registering does:

- **macOS:** creates the symlink `/usr/local/bin/obsidian` and asks for an administrator password in a system dialog.
- **Windows:** adds Obsidian to the user's `PATH`; open a new terminal afterwards.
- **Linux:** copies the CLI to `~/.local/bin/obsidian`; that folder must be on `PATH`.

After updating from an old installer, turn the setting off and on again so registration runs again.

Then re-run the check in a new shell. Per the official help, the CLI needs the app and the first command launches it if it is not running.
