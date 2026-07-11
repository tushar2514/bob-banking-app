# GitHub MCP Setup

This guide connects Bob to GitHub for the demo session.

## Step 1 — Generate a GitHub Personal Access Token

1. Go to https://github.com/settings/tokens/new
2. **Token name:** `Bob Demo`, **Expiration:** `7 days`
3. **Scopes:** `repo`, `read:user`
4. Copy the token immediately.

## Step 2 — Configure Bob

Create `.bob/mcp.json`:

```json
{
  "mcpServers": {
    "github": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-github"],
      "env": {
        "GITHUB_PERSONAL_ACCESS_TOKEN": "<YOUR_TOKEN_HERE>"
      }
    }
  }
}
```

> **Keep `.bob/mcp.json` out of version control** — it contains your token.

## Step 3 — Verify

In Bob, ask: *"List my GitHub repositories for username `<your-username>`"*
