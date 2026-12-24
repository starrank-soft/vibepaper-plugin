<p align="center"><img src="assets/logo.svg" width="72" alt="VibePaper"></p>

# VibePaper

Install once to get eight creative skills in Claude Code, Codex, Antigravity or Cursor. The plugin includes a connection to [VibePaper](https://vibepaper.io) for image, video, audio and text models, editing and canvas work.

## Install from GitHub

Use the command for your client. Run it in a terminal with the current client installed. No separate skill installer, API key or manual MCP configuration is needed.

### [Claude Code](https://code.claude.com/docs/en/plugins/install)

```sh
claude plugin install vibepaper --marketplace starrank-soft/vibepaper-plugin
```

### [Codex](https://developers.openai.com/plugins/build/plugins)

```sh
codex plugin marketplace add starrank-soft/vibepaper-plugin && codex plugin add vibepaper@vibepaper-plugins
```

If you already added the marketplace, run only the command after `&&`.

### [Antigravity](https://antigravity.google/docs/plugins/)

```sh
agy plugin install https://github.com/starrank-soft/vibepaper-plugin
```

If sign-in is pending, open `/plugin`, select **Installed → VibePaper → Sign in**.

### [Cursor](https://cursor.com/docs/plugins)

To install as a local plugin, use Git, then restart Cursor. This requires local plugins to be allowed by your organization.

```sh
git clone --depth 1 https://github.com/starrank-soft/vibepaper-plugin.git "$HOME/.cursor/plugins/local/vibepaper"
```

Use `git -C "$HOME/.cursor/plugins/local/vibepaper" pull --ff-only` for updates to this clone. If you already use a managed installation, keep a single copy of the plugin enabled.

## Install a local build

Extract the ZIP and keep the entire `vibepaper` directory, including its hidden files. From inside that directory or a local checkout, choose one option. Keep the source directory in place for clients that register a local marketplace.

| Client | Local installation |
| --- | --- |
| Claude Code | `claude plugin install vibepaper --marketplace "$PWD"` |
| Codex | `codex plugin marketplace add "$PWD" && codex plugin add vibepaper@vibepaper-plugins` |
| Antigravity | `agy plugin install "$PWD"` |
| Cursor | Place the extracted folder at `~/.cursor/plugins/local/vibepaper/` and restart Cursor. To test one CLI session, use `cursor-agent --plugin-dir "$PWD"`. |

## First use

Start a new conversation. Approve the VibePaper OAuth connection when your client prompts you. Try a read-only request first.

> Check my VibePaper credit balance. Do not generate anything.

You can also try “Write a five-second tracking shot for a perfume ad” without calling any tools. For a cost preview, ask “Compare the estimated credits for a five-second product clip on two video models. Stop before rendering.”

Generation and editing use your VibePaper credits. The skills ask for approval before spending. Check the live model list with `list_models`. Jobs appear in VibePaper History under **MCP & CLI**.

If a task stops because of your balance or model access, follow the account guide in the reply. Check that the website shows the same account you connected. When you’re ready, say “continue” in the original chat. The agent will recheck access, review existing jobs and estimate the remaining work.

## Included skills

| Skill | Use it for |
| --- | --- |
| `vibepaper-guide` | Verify the connection, upload references and work with a canvas |
| `vibepaper-generate-image` | Create images from text or references |
| `vibepaper-generate-video` | Turn text or images into video |
| `vibepaper-compare-models` | Compare models on the same prompt |
| `vibepaper-cinematic-prompting` | Write shots, camera movements, lighting and storyboards |
| `vibepaper-credits-and-cost` | Check your balance, membership and estimated costs |
| `vibepaper-iterate-and-edit` | Make variations, edit, upscale, cut out or extend |
| `vibepaper-voice-and-music` | Create voiceovers, speech and music |

Some clients prefix skills with `vibepaper:`. You can ask in plain language in any client. If skills appear but tools are missing, check that the plugin and its `vibepaper` server are enabled. Reconnect through the client if authorization expired. If you previously configured `https://mcp.vibepaper.io/mcp` manually, avoid enabling two copies.

## For maintainers

Edit `plugin.json`, `mcp.json` and the eight directories under `skills/`. The [portable package](https://agent-plugins.org/) uses Streamable HTTP. Claude Code and Cursor share `.mcp.json`. Antigravity uses `mcp_config.json` on clients with portable loading disabled. The catalogs and compatibility files are generated and committed so the repository installs directly.

Run these commands in a source checkout with Python 3.9 or later. The check and build run offline.

```sh
python3 scripts/plugin.py --sync
python3 scripts/plugin.py
python3 scripts/plugin.py --zip dist/vibepaper.zip
```

The archive command requires a new output path. For a release, bump the version in `plugin.json`, update [the changelog](CHANGELOG.md), refresh the generated files and test the local build in a clean profile. Expect eight skills and one VibePaper server in each client.

## Support

[Contact](https://vibepaper.io/contact) · [Email](mailto:pixelarrayai@gmail.com) · [Privacy](https://vibepaper.io/privacy) · [Terms](https://vibepaper.io/terms) · [MIT license](LICENSE)
