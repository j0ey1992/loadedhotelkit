# Loaded Hotel: Imagine Studio

Design an isometric room or a playable game for [Loaded Hotel](https://loadedhotel.com/studio). Try it in chat or the browser, ask for changes and choose **Save .loaded** to download an editable copy. [Try Arcade After Dark](https://loadedhotel.com/api/loaded-studio/open#arcade).

## Install

In Claude, open [Loaded Hotel: Imagine Studio](https://claude.ai/directory/loaded-hotel-imagine-studio) and connect the server. The Claude Code plugin adds a room design skill.

In Claude Code, add the marketplace with `/plugin marketplace add j0ey1992/loadedhotelkit`, then run `/plugin install loaded-studio-chat@loaded-hotel-creators`.

For Codex CLI, use `codex plugin marketplace add j0ey1992/loadedhotelkit` and then `codex plugin add loaded-studio-chat@loaded-hotel-creators`.

For Grok Build, run `grok plugin install "j0ey1992/loadedhotelkit#plugins/loaded-studio-chat"`.

Start a fresh session. If your app supports custom MCP connections, you can use the server address below directly.

## Start with a brief

> Make a rooftop arcade. Let me score ten points on each of three machines, then use the jukebox to win. Give me a play link.

Ask for a second version with a sunset palette or a different entrance. Each full play link opens a copy. The service checks the layout and simulates routes for timed games. Play through a custom puzzle to check its scoring and win condition.

## Optional sign-in

Preview without signing in, or ask “Show my Studio builds” and approve the connection on Loaded Hotel. If your client offers a choice, select OAuth with automatic registration and sign in when needed. Use the same hotel account across apps. A connected app automatically saves new designs and revisions in [Your builds](https://loadedhotel.com/studio#builds), even when Studio is closed. Ask for an unsynced preview to skip a save.

To keep a guest design later, open its play link and choose **Save to Studio** or ask a connected app to save the link. Your other guest designs stay separate. Disconnect an app or remove a draft in **Your builds**. Connections last up to 30 days. Each distinct draft is kept for 60 days, up to 100 versions. Download a .loaded copy to keep it longer.

## Connection and data

The **design-room** skill uses one Streamable HTTP MCP server at `https://loadedhotel.com/api/loaded-studio/mcp`. No API key, local program or environment variable is needed.

- `loaded_catalog` inspects pieces, templates and play links.
- `design_world` and `revise_world` return playable designs. A signed-in call syncs by default. Use `sync: false` to skip or `sync: true` to require sign-in.
- `studio_builds` lists the connected account’s synced drafts. `open_studio_build` reopens one.
- `save_to_studio` saves an existing play link to the connected account. An identical retry creates no duplicate.

The last three tools require the `studio:builds` permission. This lets the app see and save synced Imagine Studio drafts, including drafts made in other connected apps. A connection gives no access to private browser-only projects, hotel settings, purchases, publishing or deletion. Scripts, private models and local files are outside these tools. Hotel publication is a separate review process.

Loaded Hotel receives the selected template, layout, titles, messages or play link you supply. Guest designs are processed in memory. Signed-in saves keep the draft and its title, type, source and date. The preview loads public artwork from loadedhotel.com. Anyone with the full play link can copy its contents, even after the synced version is removed. Keep sensitive information out of your designs. Your chat provider may keep the conversation.

Everybody can play Loaded Hotel. Some features open at 16 and at 18. [Privacy](https://loadedhotel.com/privacy) · [Support](https://loadedhotel.com/support) · [Creator terms](https://github.com/j0ey1992/loadedhotelkit/blob/main/LICENSE.md) · [Plugin license](LICENSE)
