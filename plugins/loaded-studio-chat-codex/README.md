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

The **build-creation** skill makes any game or room with its own rules and models, and walls, floor and view that the hotel paints with Blender, for a signed-in creator. The **build-furniture** skill designs shop furniture that the hotel paints with Blender. The **build-outfit** skill makes clothes for My look and whole characters, cut with Blender on the hotel's own 3D characters. The **design-room** skill makes a quick preview from a template. All use one Streamable HTTP MCP server at `https://loadedhotel.com/api/loaded-studio/mcp`. No API key, local program or environment variable is needed.

- `loaded_catalog` inspects pieces, templates and play links.
- `design_world` and `revise_world` return playable designs. A signed-in call syncs by default. Use `sync: false` to skip or `sync: true` to require sign-in.
- `studio_builds` lists the connected account’s synced drafts. `open_studio_build` reopens one.
- `save_to_studio` saves an existing play link to the connected account. An identical retry creates no duplicate.

The last three tools require the `studio:builds` permission. A connected app can see and save your synced drafts, including work from other connected apps. It cannot delete whole drafts, access browser-only projects or local files, publish to the hotel, spend credits or change your account settings.

### Private workshop

These twelve tools require a saved account and consent that includes the workshop. A connection approved only for previews still works for those previews. To use the workshop, disconnect that app in [Your builds](https://loadedhotel.com/studio#builds) and connect it again.

| Tools | Effect |
| --- | --- |
| `my_creations`, `continue_creation`, `look_at_creation` | List your projects or read a project, including its layout, game rules and models. |
| `creation_examples`, `creation_picture`, `play_creation` | Read examples and preview images or test a copy in your open Studio page. |
| `start_creation` | Create a private game, room, furniture line or outfit. |
| `save_creation` | Update the current project. Supplied fields can overwrite existing work. |
| `paint_room` | Draw the walls, floor and view of the current project with Blender. Supplied sections replace earlier ones. |
| `paint_furniture` | Render a piece. Reusing a piece name replaces the earlier design. |
| `paint_outfit` | Cut and render a garment or a whole character. Reusing a piece name replaces the earlier design. |
| `remove_furniture` | Remove a piece from a draft furniture line or outfit. |

Review updates and removals before allowing them. Workshop projects can contain scripts and models. Playtests run on the creator's open Studio page. Studio keeps up to 40 creations for 60 days from the last change, including up to two preview images of the latest version. Only the creator can submit work for hotel review.

### Remote server and authentication

Use a single Streamable HTTP endpoint at `https://loadedhotel.com/api/loaded-studio/mcp`. It negotiates MCP 2025-11-25, 2025-06-18 or 2025-03-26. A session cookie alone never authenticates a tool call. For signed-in tools, use [resource discovery](https://loadedhotel.com/.well-known/oauth-protected-resource/api/loaded-studio/mcp) and [OAuth metadata](https://loadedhotel.com/.well-known/oauth-authorization-server). Register dynamically with a supported redirect URI. Use the authorization code flow with S256 PKCE, state, the MCP resource URL and the single scope `studio:builds`. Each user approves separately in Loaded Hotel.

Codes expire in two minutes. Access tokens last up to one hour. Refresh tokens rotate on use and replay invalidates that connection. A grant lasts at most 30 days. Revoke it at the advertised revocation endpoint or disconnect in Your builds. Disconnecting leaves the saved projects in your account. Never put credentials in a chat, project, play link or issue.

The MCP limit is 1,200 requests per IP per 15 minutes. Follow `Retry-After` on a 429. Read calls may be retried with backoff. Check current work before repeating a write. Request bodies are limited to 48 KiB as a guest or 900 KiB with authorization. Some workshop renders can take over a minute.

Loaded Hotel receives the selected template, layout, titles, messages or play link you supply. Guest designs are processed in memory. Signed-in saves keep the draft and its title, type, source and date. The preview loads public artwork from loadedhotel.com. Anyone with the full play link can copy its contents, even after the synced version is removed. Keep sensitive information out of your designs. Your chat provider may keep the conversation.

Everybody can play Loaded Hotel. Some features open at 16 and at 18. [Privacy](https://loadedhotel.com/privacy) · [Support](https://loadedhotel.com/support) · [Creator terms](https://github.com/j0ey1992/loadedhotelkit/blob/main/LICENSE.md) · [Plugin license](LICENSE)
