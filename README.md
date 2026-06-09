# FreeBitco.in Automation Bot with Browser MCP

A modern, reliable automation bot for FreeBitco.in using Browser MCP (Model Context Protocol) for enhanced browser automation and Cloudflare bypass capabilities.

## 🚀 Features

- **Browser MCP Integration**: Uses the latest Browser MCP server for reliable automation
- **Cloudflare Challenge Handling**: Multiple strategies for handling Cloudflare challenges
- **Intelligent State Detection**: Accurate page state detection and monitoring
- **Telegram Notifications**: Fully integrated Telegram notifications for status updates
- **Robust Error Handling**: Comprehensive error recovery and retry mechanisms
- **Cookie Management**: Automatic session persistence
- **Comprehensive Logging**: Structured logging with Rich console output

## 📋 Prerequisites

- Python 3.8+
- Node.js (for Browser MCP server)
- Chrome/Chromium browser

## 🛠️ Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd Freebitties
   ```

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Install Browser MCP server**:
   ```bash
   npx @browsermcp/mcp@latest
   ```

4. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

## ⚙️ Configuration

### Environment Variables

Edit the `.env` file to configure the bot:

```bash
# Browser Settings
BROWSER_HEADLESS=false          # Set to true for headless mode
BROWSER_TIMEOUT=30              # Browser timeout in seconds
DEBUG_MODE=true                 # Enable debug mode

# FreeBitco.in Settings
TARGET_URL=https://freebitco.in
ROLL_INTERVAL=3600              # Roll interval in seconds (1 hour)
MAX_RETRIES=3                   # Maximum retry attempts
CLOUDFLARE_TIMEOUT=300          # Cloudflare challenge timeout

# Telegram Integration (Fully Integrated)
TELEGRAM_ENABLED=true           # Set to true to enable
TELEGRAM_TOKEN=your_bot_token   # Your Telegram bot token
TELEGRAM_CHAT_ID=your_chat_id   # Your Telegram chat ID

# Logging
LOG_LEVEL=INFO                  # DEBUG, INFO, WARNING, ERROR
LOG_FILE=logs/freebitcoin.log   # Log file path
```

### Browser MCP Configuration

The bot uses Browser MCP for enhanced automation. The configuration is in `.claude_mcp_config.json`:

```json
{
  "mcpServers": {
    "browsermcp": {
      "command": "npx",
      "args": ["@browsermcp/mcp@latest"]
    }
  }
}
```

## 🚀 Usage

### Basic Usage

```bash
python src/main.py
```

### Docker Usage

```bash
# Build the container
docker-compose build

# Run the bot
docker-compose up -d

# View logs
docker-compose logs -f
```

### Development Mode

For development with visible browser:

```bash
# Set in .env
BROWSER_HEADLESS=false
DEBUG_MODE=true

# Run the bot
python src/main.py
```

## 📊 Features Overview

### Intelligent State Detection

The bot automatically detects various page states:

- **Cloudflare Challenge**: Detects and handles CF challenges
- **Roll Ready**: Identifies when the roll button is available
- **Roll Completed**: Detects successful rolls and time remaining
- **Error States**: Handles various error conditions

### Cloudflare Handling

Multiple strategies for Cloudflare challenges:

1. **Manual Solving**: Waits for user to solve manually
2. **Automated Solving**: Attempts automated challenge solving
3. **Refresh and Retry**: Refreshes page and retries

### Telegram Integration

Fully integrated Telegram notifications for:

- **Successful rolls** with balance and earned amount
- **Error notifications** with detailed error information
- **Cloudflare challenge alerts** when manual intervention needed
- **Bot startup/shutdown notifications** with statistics

## 🧪 Testing

Run the test suite:

```bash
# Install test dependencies
pip install pytest pytest-asyncio pytest-mock

# Run tests
pytest src/tests/ -v

# Run with coverage
pytest src/tests/ --cov=src --cov-report=html
```

## 📁 Project Structure

```
Freebitties/
├── src/
│   ├── bot/
│   │   ├── freebitcoin_bot.py      # Main bot logic
│   │   ├── state_manager.py        # Page state detection
│   │   └── action_handlers.py      # User interactions
│   ├── browser/
│   │   ├── mcp_client.py           # Browser MCP client
│   │   └── page_interactions.py    # Page interaction utilities
│   ├── utils/
│   │   ├── config.py               # Configuration management
│   │   ├── logger.py               # Logging setup
│   │   └── telegram.py             # Telegram notifications
│   ├── tests/                      # Test suite
│   └── main.py                     # Entry point
├── config/
│   ├── settings.yaml               # YAML configuration
│   └── cookies.json                # Saved cookies (auto-generated)
├── logs/                           # Log files
├── .env                            # Environment variables
├── requirements.txt                # Python dependencies
├── docker-compose.yml              # Docker configuration
└── README.md                       # This file
```

## 🔧 Troubleshooting

### Common Issues

1. **Browser not starting**:
   ```bash
   # Install Browser MCP server
   npx @browsermcp/mcp@latest
   ```

2. **Cloudflare challenges**:
   - Set `BROWSER_HEADLESS=false` for manual solving
   - Increase `CLOUDFLARE_TIMEOUT` for more time

3. **Telegram not working**:
   - Verify `TELEGRAM_TOKEN` and `TELEGRAM_CHAT_ID`
   - Test with: `python -c "from src.utils.telegram import TelegramNotifier; import asyncio; asyncio.run(TelegramNotifier(config).test_connection())"`

4. **Permission errors**:
   ```bash
   # Create necessary directories
   mkdir -p logs config
   chmod 755 logs config
   ```

### Debug Mode

Enable debug mode for detailed logging:

```bash
# In .env
DEBUG_MODE=true
LOG_LEVEL=DEBUG
BROWSER_HEADLESS=false
```

## 📈 Monitoring

The bot provides comprehensive monitoring:

- **Structured Logging**: JSON logs for easy parsing
- **Health Metrics**: Success rates, error counts, uptime
- **Telegram Alerts**: Real-time notifications with earnings info
- **Screenshot Capture**: Automatic screenshots on errors

## 🔒 Security

- **Cookie Encryption**: Cookies are stored securely
- **No Credential Storage**: No passwords or sensitive data stored
- **Stealth Mode**: Anti-detection measures implemented
- **Secure Headers**: Proper browser security headers

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is for educational purposes only. Use responsibly and in accordance with FreeBitco.in's terms of service.

## ⚠️ Disclaimer

This bot is provided as-is for educational purposes. Users are responsible for complying with FreeBitco.in's terms of service and applicable laws. The authors are not responsible for any misuse or consequences of using this software.

## 🆘 Support

For issues and questions:

1. Check the troubleshooting section
2. Review the logs in `logs/freebitcoin.log`
3. Enable debug mode for detailed information
4. Create an issue with detailed information

---

**Happy Rolling! 🎲**