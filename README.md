# Hia Wiki Memory Ecosystem (MCP v1, Agent v1)

A revolutionary knowledge management architecture designed as a "Plug & Play" ecosystem for Modern AI Agents (Claude Desktop, OpenClaw, etc.).

This ecosystem empowers AI models with a persistent, vector-searchable, long-term memory system entirely stored in local Markdown files, providing seamless context across sessions.

---

## 🌟 Why No "Skill" Package? (Architecture v3.1)

In previous versions, we relied on a standalone "Skill" package to teach AI how to use the memory system. We have now evolved to a **Pure MCP-Native Architecture**:
- The **MCP Server** exposes powerful memory management tools directly to the host platform.
- The **Librarian Agent Prompt** acts as the persona that flawlessly operates these tools.
- **Result:** You no longer need to copy or install rigid "Skill" files. Setup is now a simple 2-step process!

---

## 🚀 Quick Setup Guide (2 Steps)

### 1. For Claude Desktop Users

1. **Configure MCP Server:** Open your `claude_desktop_config.json` and add the config found in [`hia-wiki-memory-agent/claude_desktop_config.example.json`](hia-wiki-memory-agent/claude_desktop_config.example.json).
2. **Setup the Persona:** Create a new Project in Claude, and paste the exact contents of [`hia-wiki-memory-agent/prompts/librarian_system_prompt.md`](hia-wiki-memory-agent/prompts/librarian_system_prompt.md) into the **Custom Instructions** box.

### 2. For OpenClaw Users

1. **Configure MCP Server:** Go to the MCP section in OpenClaw and point it to the python script using the configuration in [`hia-wiki-memory-agent/openclaw_config.example.json`](hia-wiki-memory-agent/openclaw_config.example.json).
2. **Setup the Agent:** Create a new Custom Agent in OpenClaw and paste the exact contents of [`hia-wiki-memory-agent/prompts/librarian_system_prompt.md`](hia-wiki-memory-agent/prompts/librarian_system_prompt.md) into the System Prompt area.

---

## 📂 Ecosystem Structure

- **`hia-wiki-mcp-server/`**: The core Python backend. Implements the Model Context Protocol (MCP) to read, write, vector-search, and rebuild the Markdown memory database.
- **`hia-wiki-memory-agent/`**: Contains the System Prompts (The "Librarian" Persona) and configuration templates for modern LLM interfaces.

---

## 🧠 Dashboard

The system automatically generates a stunning, premium HTML Dashboard (`dashboard.html`) in your Memory Vault. It renders your markdown files complete with Glassmorphism Metadata Cards and Hashtag Badges, giving you a beautiful visual overview of what the Agent remembers.
