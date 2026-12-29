# Loaded Hotel: Imagine Studio

Design an isometric room or a playable game for [Loaded Hotel](https://loadedhotel.com/studio). Try it in chat or the browser, ask for changes and choose **Save .loaded** to download an editable copy. [Try Arcade After Dark](https://loadedhotel.com/api/loaded-studio/open#arcade).

## Install

In Claude, [add Loaded Hotel: Imagine Studio](https://claude.ai/plugins/id/78bccdd5-07b5-4483-82c8-3630028fd497%40anthropic-plugin-directory) for the design skill and the tools. You can also [connect just the server](https://claude.ai/directory/loaded-hotel-imagine-studio).

In Claude Code, add the marketplace with `/plugin marketplace add j0ey1992/loadedhotelkit`, then run `/plugin install loaded-studio-chat@loaded-hotel-creators`.

For Codex CLI, use `codex plugin marketplace add j0ey1992/loadedhotelkit` and then `codex plugin add loaded-studio-chat@loaded-hotel-creators`.

For Grok Build, run `grok plugin install "j0ey1992/loadedhotelkit#plugins/loaded-studio-chat"`. Grok Build can require authorization before loading tools. To connect, open `/mcps`, select `loaded-studio` and press `i`. To skip sign-in, ask the design-room skill for a guest starter.

In Grok Bot or Cursor, add `https://loadedhotel.com/api/loaded-studio/mcp` as a remote MCP server named `loaded-studio`. The GitHub catalog also includes a Cursor plugin manifest, the design skill and the same remote server.

For other apps, add **Loaded Hotel: Imagine Studio** as a custom remote MCP server using `https://loadedhotel.com/api/loaded-studio/mcp`. Select **Streamable HTTP**. Choose **OAuth** for sync, or **None** for guest tools where available.

| App | Where to add it |
| --- | --- |
| [Perplexity](https://www.perplexity.ai/help-center/en/articles/13915507-adding-custom-remote-connectors) | Open Plugins → Add custom → Add MCP connector → Remote. Enter the address and choose Add as plugin. |
| [Windsurf](https://docs.devin.ai/windsurf/plugins/cascade/mcp) | In Cascade, choose Add Server. For manual setup use the configuration below. |
| [Replit](https://replit.com/integrations?mcp=eyJkaXNwbGF5TmFtZSI6IkxvYWRlZCBIb3RlbDogSW1hZ2luZSBTdHVkaW8iLCJiYXNlVXJsIjoiaHR0cHM6Ly9sb2FkZWRob3RlbC5jb20vYXBpL2xvYWRlZC1zdHVkaW8vbWNwIn0%3D) | Follow the install link, check the server name and address, then choose Test & save. |
| [Lovable](https://docs.lovable.dev/integrations/custom-mcp) | In Connectors, choose Add custom → MCP server. Use Direct connection and Only me for a personal setup. |
| [Bolt.new](https://bolt.new/blog/introducing-connectors) | Open Settings → Connectors → Manage connectors and add a custom connector with the server address. |

For Windsurf, merge this entry into your existing `mcpServers` object. Keep any other servers.

```json
{
  "mcpServers": {
    "loaded-studio": {
      "serverUrl": "https://loadedhotel.com/api/loaded-studio/mcp"
    }
  }
}
```

Start a fresh session after installing. Custom connections give you the server tools. The design-room skill comes with the plugin package.

## Start with a brief

> Make a rooftop arcade. Let me score ten points on each of three machines, then use the jukebox to win. Give me a play link.

Ask for a second version with a sunset palette or a different entrance. Each full play link opens a copy. The service checks the layout and simulates routes for timed games. Play through a custom puzzle to check its scoring and win condition.

## Optional sign-in

Preview without signing in, or ask “Show my Studio builds” and approve the connection on Loaded Hotel. If your client offers a choice, select OAuth with automatic registration and sign in when needed. Use the same hotel account across apps. A connected app automatically saves new designs and revisions in [Your builds](https://loadedhotel.com/studio#builds), even when Studio is closed. Ask for an unsynced preview to skip a save.

If the app asks for authorization first, open a guest [rooftop race](https://loadedhotel.com/api/loaded-studio/open#play=sprint&title=Skyline+Dash&palette=sunset&seconds=60), [crystal hunt](https://loadedhotel.com/api/loaded-studio/open#play=collect&title=Crystal+Cove&palette=coast&seconds=90) or [piano lounge](https://loadedhotel.com/api/loaded-studio/open#play=lounge&title=After+Hours&palette=midnight). These starters run in your browser. The full design tools and a connection are separate choices.

To keep a guest design later, open its play link and choose **Save to Studio** or ask a connected app to save the link. Your other guest designs stay separate. Disconnect an app or remove a draft in **Your builds**. Connections last up to 30 days. Each distinct draft is kept for 60 days, up to 100 versions. Download a .loaded copy to keep it longer.

## Connection and data

The **build-creation** skill makes any game or room with its own rules, models and floor, for a signed-in creator. The **build-furniture** skill designs shop furniture that the hotel paints with Blender. The **design-room** skill makes a quick preview from a template. All use one Streamable HTTP MCP server at `https://loadedhotel.com/api/loaded-studio/mcp`. No API key, local program or environment variable is needed.

- `loaded_catalog` inspects pieces, templates and play links.
- `design_world` and `revise_world` return playable designs. A signed-in call syncs by default. Use `sync: false` to skip or `sync: true` to require sign-in.
- `studio_builds` lists the connected account’s synced drafts. `open_studio_build` reopens one.
- `save_to_studio` saves an existing play link to the connected account. An identical retry creates no duplicate.

The last three tools require the `studio:builds` permission. This lets the app see and save synced Imagine Studio drafts, including drafts made in other connected apps. A connection gives no access to private browser-only projects, hotel settings, purchases, publishing or deletion. Scripts, private models and local files are outside these tools. Hotel publication is a separate review process.

Loaded Hotel receives the selected template, layout, titles, messages or play link you supply. Guest designs are processed in memory. Signed-in saves keep the draft and its title, type, source and date. The preview loads public artwork from loadedhotel.com. Anyone with the full play link can copy its contents, even after the synced version is removed. Keep sensitive information out of your designs. Your chat provider may keep the conversation.

Everybody can play Loaded Hotel. Some features open at 16 and at 18. [Privacy](https://loadedhotel.com/privacy) · [Support](https://loadedhotel.com/support) · [Creator terms](https://github.com/j0ey1992/loadedhotelkit/blob/main/LICENSE.md) · [Plugin license](LICENSE)
