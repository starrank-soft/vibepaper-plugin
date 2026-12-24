---
name: vibepaper-guide
description: >-
  Read first before using any VibePaper tool (the VibePaper plugin or the
  vibepaper MCP at mcp.vibepaper.io). Covers sign-in, the generation flow
  (list_models, get_model_schema, estimate_generation_cost, create_generation,
  wait_generation_job), uploads, edits, credits, canvases, and what to do on
  errors. Use for any AI image, video, audio, voice, music or text generation
  through VibePaper.
---
# VibePaper guide

VibePaper (vibepaper.io) is a cinematic AI creative workspace. Its MCP server lets an agent run the same image, video, audio and text models the web app offers, charged to the user's VibePaper credits. Jobs made here also show up in the user's VibePaper History under **MCP & CLI**.

## Getting started

Use the VibePaper tools and skills exposed by the current client. Match the names below to the client's actual tool and skill names, including any namespace prefix. The plugin bundles the skills and connection. No additional installs are needed.

When asked to set up or verify the plugin, check `account_status` once. If authorization is required, direct the user to sign in through the client's VibePaper connection. Never ask for tokens or API keys. After sign-in, retry the read-only check and report the result. Do not start a generation or edit to test the connection.

If the tools are missing, check that the plugin and its MCP server are enabled, then start a new session. If a call returns 401, reconnect VibePaper through the client. Prompt writing alone works without a connection.

## The core loop

1. `list_models` with `kind` set to `image`, `video`, `audio` or `text`. Never guess a model id; copy it from this list.
2. `get_model_schema` for the chosen model: allowed params (aspect ratio, duration, resolution, audio, seed…) and pricing.
3. `estimate_generation_cost` with the exact `model`, `prompt`, `params`, `assetIds` and `outputCount` you plan to submit.
4. Check access and the full estimate as described under Credits. Show the cost and get approval before spending.
5. `create_generation`. Pass `wait: true` for images; for video submit, then `wait_generation_job` (videos can take minutes).
6. Show the outputs as links or inline media, with the model name and the credits spent.

## Reference media

- Public https link: `import_asset_url` → `assetId`. Never pass raw URLs to `create_generation`.
- Local file in a terminal agent: `presign_asset_upload` → PUT the bytes → `complete_asset_upload`.
- Web chat clients that cannot PUT files: `upload_asset_widget`, give the user the page, then poll `get_asset`.
- Seedance 2.x with image references: call `certify_asset` first (`wait: true`).
- Reuse earlier results with `list_assets` and `reference_job_outputs`.

## Edits and operations

`list_edit_models` (image edit, expand) and `list_operations` (upscale, cutout, trim, compose, …), then `estimate_edit_cost` → confirm credits → `create_edit` → `wait_edit_job`. `extract_frame` turns a video frame into an image asset.

## Credits

Compare the estimate with `pointsRemaining`. Use `account_status` if the balance is missing and before a batch. Compare the total for all planned jobs with the balance once, excluding mutually exclusive alternatives. With `positiveBalanceRequired`, zero up front means usage is billed later and a positive balance is needed.

Follow these steps if an estimate returns `accessIssue`, the planned work exceeds the balance, or a submission, Canvas action or job reports `INSUFFICIENT_POINTS`, `INSUFFICIENT_BALANCE`, `PAID_CREDITS_REQUIRED` or `MODEL_SUBSCRIPTION_REQUIRED`.

- Pause new submissions. In the user's language, explain what stopped and what has already run. Give the estimate, available credits and shortfall when known. Distinguish paid credits and model access from a low balance. Extra credits cannot unlock a restricted model. For team allocations, suggest checking with the team owner.
- Include one clickable [VibePaper credits and model access](https://vibepaper.io/workspace/subscription?tab=access) link in the reply. Prefer the returned `accessIssue.guideUrl` or `creditGuideUrl`. Ask the user to check the same VibePaper account, then return here and say “continue”. Never open checkout or request payment details.
- On “continue”, check `account_status` and re-estimate the remaining work using the original settings and asset IDs. Check existing job IDs first. Skip completed or pending work and resolve ambiguous submissions before retrying. Get approval for any unapproved or changed cost or scope. Never retry automatically.

If the user only asks for their balance and it is empty, include the same information link without a retry prompt. A balance check or quote alone never authorizes spending. Omit the link for unrelated failures and for work the account can cover.

## Canvas

Only work on a canvas when the user asks. For a new canvas, call `create_canvas` with `canvasName` and a unique `idempotencyKey`. Reuse the key on retries. For an existing canvas, call `connect_canvas` with its `canvasId` or exact `canvasName`. Ask which canvas to use if several match.

Pass `canvas.id` as `canvasId` to `canvas_read`, `canvas_query`, `canvas_edit`, `canvas_exec` or `import_to_canvas`. Share the returned `openUrl`.

## Errors

- 401: reconnect the plugin.
- Validation errors: re-read `get_model_schema` and fix params; do not invent fields.
- For other job failures, explain the error and offer one appropriate next step.
- `cancel_generation_job` / `cancel_edit_job` stop jobs the user no longer wants.
