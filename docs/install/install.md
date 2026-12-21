# Install Yajuu Senpai

[Home](../../README.md) · **English** · [繁體中文](install.zh-TW.md) · [日本語](install.ja.md)

Use Codex Desktop on Mac or Windows. You won't need a terminal. Already installed? Skip to [Show your pet](#show-your-pet).

## Ask Codex to install it

Open a new local chat in Codex Desktop on this computer. Copy the entire message below, paste it into the chat and send it.

```text
Please install the desktop pet 野獣先輩 on this computer.
From https://github.com/suwa68/inmu-codex-pet under pets/yajuu-senpai/,
download only pet.json and spritesheet.webp and validate both files.
Put them in pets/yajuu-senpai/ under my Codex home (CODEX_HOME, default ~/.codex).
If that folder exists, stop without overwriting it. Don't run downloaded code.
When you're done, tell me how to show the pet on my desktop.
```

Once installed, follow the steps below to select your pet. If you already have the ZIP or Codex can't download the files, you can [copy the folder yourself](#copy-the-folder-yourself).

## Show your pet

1. In Codex Desktop, open **Settings → Pets** and select **Refresh**.
2. Look for the Japanese name **野獣先輩** and select it.
3. If the pet is still hidden, enter `/pet` in the chat box or choose **Show pet** from the command menu. Entering `/pet` again hides it.

## Copy the folder yourself

1. [Download the ZIP](https://api.github.com/repos/suwa68/inmu-codex-pet/zipball). Double-click it on Mac, or right-click and choose **Extract All** on Windows. Already unzipped it? Start at step 2.
2. Open the extracted folder, open `pets` and copy the whole `yajuu-senpai` folder. If you have the single-pet ZIP, you'll see `yajuu-senpai` as soon as you unzip it.
3. Open the destination on your computer.
   - **Mac** — In Finder, press **⌘ + Shift + G**, paste `~/.codex` and press Return.
   - **Windows** — Press **Win + E** to open File Explorer. Paste `%USERPROFILE%\.codex` into the address bar and press Enter.
4. Open the `pets` folder there, or create it if it's missing. If it already contains `yajuu-senpai`, skip to step 5. Otherwise, paste the folder you copied.
5. Return to Codex Desktop and [show your pet](#show-your-pet).

**Missing from the list?** Open the `yajuu-senpai` folder you copied. You should see both files immediately. If you see another folder with the same name, put the inner folder directly under `pets` and select **Refresh** again.

```text
pets/
└── yajuu-senpai/
    ├── pet.json
    └── spritesheet.webp
```

If you set a custom `CODEX_HOME`, use the `pets` folder inside it.

## Uninstall

To hide the pet temporarily, enter `/pet`. To remove it, select another pet first. Move only the installed `yajuu-senpai` folder to the Trash or Recycle Bin. Keep `pets` and all other pets in place.

[Pet controls](https://learn.chatgpt.com/docs/pets) · [Report an installation problem](https://github.com/suwa68/inmu-codex-pet/issues/new?template=bug-report.yml)
