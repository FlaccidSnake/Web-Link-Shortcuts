# Web Links Bubbles - Anki Addon

Adds a dockable panel of customizable emoji bubbles to the side of your Anki window for one-click access to websites, local programs, and Anki keyboard shortcuts.

## Use Case
I sync with a friend's cards using Google Drive. This is a manual, inefficient way of doing it, but it's easy. I want to streamline this process a little by having drive links for the different folders we use built into Anki, without me having to click through anything every time I restart my computer,  or lose web browser shortcuts in the throng  of other junk I've bookmarked. Making a dedicated addon was somehow easier than doing all that.

I added the feature to activate an in-Anki shortcut, because I want a visual reminder to turn on auto-advance when I'm reviewing.

## Features

- **Dockable Bubble Panel**: Adds a clean, theme-aware (light/dark mode) panel of 45×45px emoji buttons to the left or right side of Anki's main window.
- **Web Links, Local Apps & Shortcuts**: Each bubble can open a website, launch a local program/file, or trigger an in-program Anki shortcut (such as `Shift+A` for Auto Advance).
- **Visual Configuration**: Add, edit, delete, and reorder bubbles through a graphical dialog with a built-in shortcut recorder.

## Usage

### First Time Setup
After installing and restarting Anki, a panel appears on the right side of the main window with three default links:
- 📚 Anki Manual
- 🎓 Anki Forums
- 🔍 AnkiWeb

### Opening Configuration
- Right-click any bubble and select **Configure Web Links...**, or
- Go to **Tools → Add-ons**, select **Web Links Bubbles**, and click **Config**.

### Adding & Managing Bubbles
1. Click **Add Link** (or select an existing item and click **Edit Link**).
2. Fill in the fields:
   - **Emoji**: The icon displayed on the bubble (e.g., `🔗`, `📚`, `⏩`).
     - *Emoji picker shortcuts:* `Win + .` (Windows) or `Cmd + Ctrl + Space` (macOS).
   - **Title**: Tooltip text shown on hover.
   - **Action / URL**: Enter one of the following:
     - **Web URL**: `https://example.com`
     - **Local program or file**: `C:\Path\To\App.exe` or `/Applications/App.app`
     - **In-program shortcut**: `shortcut:Shift+A` (or click **Record Shortcut…** and press the key combination).
3. Use **Move Up**, **Move Down**, or **Delete Link** to organize the panel, then click **OK** to save and refresh immediately.

## Troubleshooting

    Bubbles don't appear: Restart Anki after installation and ensure at least one item is configured.

    Local program won't open: Verify the full file path exists and has no typos.

    Shortcut doesn't trigger: Confirm the shortcut matches an active Anki keybinding (e.g., shortcut:Shift+A while reviewing) and isn't overridden by another add-on.

## Changelog
### Version 1.1.0

    Added support for triggering in-program Anki keyboard shortcuts using the shortcut: prefix (e.g., shortcut:Shift+A).

    Added a Record Shortcut… button in the Add/Edit dialog to capture key combinations automatically.

    Prevented bubble clicks from stealing keyboard focus from the Reviewer or Browser.

### Version 1.0.1

    Added feature to link to local programs and files, not just websites.

### Version 1.0.0

    Initial release.

    Add, edit, delete, and reorder web links with customizable emoji icons and hover titles.