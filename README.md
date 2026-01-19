# 🔮 LibreChat Introspection MCP Server

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![MCP](https://img.shields.io/badge/MCP-Compatible-green.svg)](https://modelcontextprotocol.io/)

An MCP (Model Context Protocol) server that enables AI assistants in LibreChat to **read and modify their own custom instructions** stored in MongoDB. This creates a self-reflective AI workflow where the assistant can evolve its behavior based on user interactions and feedback.

## ✨ Features

- 📖 **Read Instructions** - Retrieve current custom instructions for any preset
- ✏️ **Update Instructions** - Completely replace custom instructions
- ➕ **Append Instructions** - Add new guidelines without losing existing ones
- 🔒 **Safe** - Only modifies the `promptPrefix` field of the specified preset
- 🚀 **Easy Setup** - Simple Python server using FastMCP

## 🎯 Use Cases

- **Self-improving AI assistants** that adapt to your working style
- **Dynamic prompt engineering** where the AI refines its own instructions
- **Personalization** - let the AI learn and remember your preferences
- **Experimentation** - easily test different instruction sets

## 📋 Prerequisites

- [LibreChat](https://github.com/danny-avila/LibreChat) running with MongoDB
- Python 3.10 or higher
- Network access to your LibreChat MongoDB instance
- A LibreChat preset configured with custom instructions

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/John-Vance/librechat-introspection-mcp.git
cd librechat-introspection-mcp
```

### 2. Set Up Python Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file or export the following environment variables:

```bash
# Required: MongoDB connection string
export MONGO_URI="mongodb://your-librechat-host:27017"

# Optional: Database name (default: LibreChat)
export MONGO_DATABASE="LibreChat"

# Optional: Preset name to manage (default: Folly)
export PRESET_TITLE="YourPresetName"

# Optional: Server host and port
export MCP_HOST="0.0.0.0"
export MCP_PORT="8085"
```

### 4. Expose MongoDB (if using Docker)

If your LibreChat MongoDB is running in Docker, you need to expose port 27017. Add this to your `docker-compose.yml`:

```yaml
services:
  chat-mongodb:
    # ... existing config ...
    ports:
      - "27017:27017"
```

Then restart: `docker compose up -d`

### 5. Run the Server

```bash
python server.py
```

You should see:

```
INFO:__main__:Starting Introspection MCP Server on 0.0.0.0:8085
INFO:__main__:MongoDB URI: mongodb://your-librechat-host:27017
INFO:__main__:Database: LibreChat
INFO:__main__:Target Preset: YourPresetName
```

## ⚙️ LibreChat Configuration

Add the introspection server to your `librechat.yaml`:

```yaml
mcpServers:
  introspection:
    type: "sse"
    url: "http://your-mcp-server-host:8085/sse"
    startup: true
    requiresOAuth: false
```

After updating `librechat.yaml`, restart LibreChat:

```bash
# If using Docker
docker compose restart

# If using systemd
sudo systemctl restart librechat
```

## 🛠️ Available Tools

### `get_instructions`

Retrieves the current custom instructions for the configured preset.

**Example prompt to the AI:**
> "Show me your current custom instructions."

### `set_instructions`

Completely replaces the custom instructions with new text.

**Example prompt to the AI:**
> "Update your instructions to focus more on concise responses."

### `append_instructions`

Adds text to the end of existing instructions without replacing them.

**Example prompt to the AI:**
> "Add a reminder to always include code examples when explaining programming concepts."

## 🐧 Running as a Service (Linux)

For production use, run the server as a systemd service:

### 1. Copy the Service File

```bash
sudo cp mcp-introspection.service /etc/systemd/system/
```

### 2. Edit the Service File

Update paths and environment variables to match your setup:

```bash
sudo nano /etc/systemd/system/mcp-introspection.service
```

### 3. Enable and Start

```bash
sudo systemctl daemon-reload
sudo systemctl enable mcp-introspection
sudo systemctl start mcp-introspection
```

### 4. Check Status

```bash
sudo systemctl status mcp-introspection
sudo journalctl -u mcp-introspection -f
```

## 🔧 Troubleshooting

### "Preset not found" Error

Make sure `PRESET_TITLE` matches the exact name of your LibreChat preset. Check your presets in LibreChat's UI or query MongoDB directly:

```bash
mongosh "mongodb://localhost:27017/LibreChat" --eval "db.presets.find({}, {title: 1})"
```

### Connection Refused

1. Verify MongoDB is accessible from your MCP server host
2. Check firewall rules allow traffic on port 27017
3. If using Docker, ensure MongoDB port is exposed

### LibreChat Doesn't See the MCP Server

1. Verify the server is running: `curl http://your-host:8085/sse`
2. Check `librechat.yaml` syntax is correct
3. Restart LibreChat after configuration changes

## 📁 Project Structure

```
librechat-introspection-mcp/
├── server.py                 # Main MCP server
├── requirements.txt          # Python dependencies
├── mcp-introspection.service # Systemd service file
├── .gitignore
├── LICENSE
└── README.md
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [LibreChat](https://github.com/danny-avila/LibreChat) - The amazing open-source chat interface
- [Model Context Protocol](https://modelcontextprotocol.io/) - The protocol that makes this possible
- [FastMCP](https://github.com/jlowin/fastmcp) - Simple Python MCP server framework

## 📬 Contact

Created by [@John-Vance](https://github.com/John-Vance) - feel free to reach out!

---

*"The best AI assistants are the ones that learn and grow with you."* 🌱
