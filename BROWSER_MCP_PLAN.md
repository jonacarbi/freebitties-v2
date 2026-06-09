# FreeBitco.in Automation with Browser MCP

## Project Overview
A fresh approach to automating FreeBitco.in using Browser MCP (Model Context Protocol) for more reliable and maintainable automation compared to the previous DrissionPage/Selenium approach.

## Why Browser MCP?

### Advantages over Previous Approach
- **Native Browser Integration**: Direct browser control without detection issues
- **Better Error Handling**: More robust error recovery and state management
- **Simplified Architecture**: Cleaner separation of concerns
- **Enhanced Debugging**: Better visibility into browser state and actions
- **Cloudflare Resilience**: More human-like interaction patterns

### Previous Issues Addressed
- ❌ **Infinite CloudflareBypasser loops** → ✅ Direct browser interaction
- ❌ **False positive detections** → ✅ Precise element targeting
- ❌ **Complex DrissionPage setup** → ✅ Standard browser MCP
- ❌ **Detection by anti-bot systems** → ✅ More natural automation

## Technical Architecture

### Core Components

#### 1. Browser MCP Client
```python
# Main automation controller
class FreeBitcoinBot:
    def __init__(self):
        self.browser_client = BrowserMCPClient()
        self.state_manager = StateManager()
        self.logger = StructuredLogger()
    
    async def run_cycle(self):
        # Main automation cycle
        pass
```

#### 2. State Management
```python
class StateManager:
    - track_page_state()
    - detect_cloudflare_challenge()
    - verify_roll_button_ready()
    - monitor_time_remaining()
```

#### 3. Action Handlers
```python
class ActionHandlers:
    - handle_cloudflare_challenge()
    - click_roll_button()
    - inject_cookies()
    - close_popups()
```

## Implementation Plan

### Phase 1: Foundation Setup (Day 1)
- [ ] Set up Browser MCP client
- [ ] Create basic project structure
- [ ] Implement logging and configuration
- [ ] Test basic browser navigation

### Phase 2: Core Automation (Day 2)
- [ ] Implement page state detection
- [ ] Create roll button interaction
- [ ] Add cookie management
- [ ] Implement time remaining detection

### Phase 3: Cloudflare Handling (Day 3)
- [ ] Cloudflare challenge detection
- [ ] Manual intervention framework
- [ ] Automated challenge solving (if possible)
- [ ] Fallback strategies

### Phase 4: Production Features (Day 4)
- [ ] Telegram notifications
- [ ] Error recovery mechanisms
- [ ] Scheduling and timing
- [ ] Health monitoring

### Phase 5: Testing & Deployment (Day 5)
- [ ] End-to-end testing
- [ ] Docker containerization
- [ ] Production deployment
- [ ] Monitoring setup

## Key Features

### 1. Intelligent State Detection
```python
async def detect_page_state(self):
    """Detect current page state with high accuracy."""
    states = {
        'cloudflare_challenge': self._check_cf_challenge(),
        'roll_ready': self._check_roll_button(),
        'roll_completed': self._check_time_remaining(),
        'error_page': self._check_error_state()
    }
    return states
```

### 2. Robust Cloudflare Handling
```python
async def handle_cloudflare_challenge(self):
    """Handle CF challenges with multiple strategies."""
    strategies = [
        self._wait_for_manual_solve,
        self._attempt_automated_solve,
        self._refresh_and_retry
    ]
    
    for strategy in strategies:
        if await strategy():
            return True
    return False
```

### 3. Precise Element Interaction
```python
async def click_roll_button(self):
    """Click roll button with verification."""
    # Verify element exists and is correct
    button = await self.browser.find_element('#free_play_form_button')
    if not button or button.value != 'ROLL!':
        return False
    
    # Execute click with form submission
    await button.click()
    await self._verify_roll_submission()
    return True
```

## File Structure
```
/Users/jonacarbi/Freebitties/
├── README.md
├── BROWSER_MCP_PLAN.md (this file)
├── requirements.txt
├── .env.example
├── docker-compose.yml
├── src/
│   ├── __init__.py
│   ├── main.py
│   ├── bot/
│   │   ├── __init__.py
│   │   ├── freebitcoin_bot.py
│   │   ├── state_manager.py
│   │   └── action_handlers.py
│   ├── browser/
│   │   ├── __init__.py
│   │   ├── mcp_client.py
│   │   └── page_interactions.py
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── logger.py
│   │   ├── config.py
│   │   └── telegram.py
│   └── tests/
│       ├── __init__.py
│       ├── test_bot.py
│       └── test_browser.py
├── config/
│   ├── cookies.json
│   └── settings.yaml
└── logs/
    └── .gitkeep
```

## Configuration Management

### Environment Variables
```bash
# Browser Settings
BROWSER_HEADLESS=false
BROWSER_TIMEOUT=30
DEBUG_MODE=true

# FreeBitco.in Settings
TARGET_URL=https://freebitco.in
COOKIES_FILE=config/cookies.json
ROLL_INTERVAL=3600

# Telegram Integration
TELEGRAM_ENABLED=true
TELEGRAM_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/freebitcoin.log
```

### Settings File (YAML)
```yaml
browser:
  headless: false
  timeout: 30
  user_agent: "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
  
automation:
  max_retries: 3
  retry_delay: 5
  cloudflare_timeout: 300
  
selectors:
  roll_button: "#free_play_form_button"
  time_remaining: "#time_remaining"
  balance: "#balance"
  cloudflare_container: "#freeplay_form_cf_turnstile"
```

## Error Handling Strategy

### 1. Graceful Degradation
- Manual intervention prompts
- Automatic retry with backoff
- State recovery mechanisms

### 2. Comprehensive Logging
- Structured JSON logging
- Screenshot capture on errors
- Performance metrics

### 3. Health Monitoring
- Heartbeat checks
- Success rate tracking
- Alert thresholds

## Testing Strategy

### 1. Unit Tests
- Individual component testing
- Mock browser interactions
- State management validation

### 2. Integration Tests
- End-to-end automation flows
- Cloudflare challenge scenarios
- Error recovery testing

### 3. Manual Testing
- Real browser interaction
- Edge case validation
- Performance verification

## Deployment Strategy

### Development
- Local development with visible browser
- Hot reloading for rapid iteration
- Comprehensive logging

### Production
- Docker containerization
- Headless browser mode
- Automated health checks
- Log aggregation

## Success Metrics

### Primary Goals
- ✅ **100% reliable roll button clicking**
- ✅ **Successful Cloudflare challenge handling**
- ✅ **Zero infinite loops or hangs**
- ✅ **Accurate time remaining detection**

### Secondary Goals
- ✅ **Sub-5 second response times**
- ✅ **95%+ uptime**
- ✅ **Comprehensive error reporting**
- ✅ **Easy maintenance and updates**

## Next Steps

1. **Set up development environment**
2. **Install Browser MCP dependencies**
3. **Create basic project structure**
4. **Implement core browser client**
5. **Test basic navigation and interaction**

---

*This plan provides a solid foundation for building a more reliable and maintainable FreeBitco.in automation system using Browser MCP technology.*