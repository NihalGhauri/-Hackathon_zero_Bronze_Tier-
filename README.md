# Personal AI Employee - Bronze Tier Implementation

This project implements the Bronze Tier requirements of the Personal AI Employee Hackathon 0: Building Autonomous FTEs in 2026.

## Bronze Tier Achievements ✅

1. **Obsidian vault with Dashboard.md and Company_Handbook.md** - Complete
2. **One working Watcher script (Gmail OR file system monitoring)** - File system monitoring implemented
3. **Claude Code successfully reading from and writing to the vault** - Complete
4. **Basic folder structure: /Inbox, /Needs_Action, /Done** - Complete
5. **All AI functionality implemented as Agent Skills** - Demonstrated

## Architecture Overview

```
AI_Employee_Vault/
├── Dashboard.md          # Central monitoring dashboard
├── Company_Handbook.md   # Rules and guidelines for AI Employee
├── Business_Goals.md     # Business objectives and targets
├── Inbox/               # Incoming files and notifications
├── Needs_Action/        # Files requiring processing
├── Done/                # Completed tasks
├── Logs/                # System logs
├── Plans/               # Generated plans for tasks
└── Pending_Approval/    # Items requiring human approval
```

## Components

### 1. File System Watcher (`filesystem_watcher.py`)
Monitors the vault for new files and creates action items when new files are detected in designated drop zones.

### 2. Orchestrator (`orchestrator.py`)
Coordinates the various components of the AI Employee system, including starting watchers, processing tasks, and maintaining system health.

### 3. Vault Interactions (`vault_interactions.py`)
Demonstrates how Claude Code can interact with the Obsidian vault by reading and writing files.

### 4. Supporting Files
- `requirements.txt` - Dependencies for the project
- `test_bronze_tier.py` - Verification script for Bronze Tier requirements

## Setup Instructions

1. Install required dependencies:
```bash
pip install -r requirements.txt
```

2. Run the orchestrator to start the AI Employee system:
```bash
python orchestrator.py
```

3. Alternatively, run the file system watcher directly:
```bash
python filesystem_watcher.py
```

4. Test the Bronze Tier functionality:
```bash
python test_bronze_tier.py
```

## How It Works

1. **Monitoring**: The file system watcher continuously monitors the vault for new files
2. **Detection**: When a file appears in the Inbox folder, it's detected by the watcher
3. **Action Creation**: An action file is created in the Needs_Action folder with metadata
4. **Processing**: The orchestrator coordinates processing of action items
5. **Completion**: Processed items are moved to the Done folder

## Security & Privacy

- All data stored locally in the Obsidian vault
- No external APIs currently integrated (future Silver/Gold tiers)
- Human-in-the-loop approach for sensitive actions

## Next Steps (Silver/Gold Tiers)

- Add Gmail and WhatsApp watchers
- Implement MCP servers for external actions
- Create LinkedIn posting capabilities
- Add accounting system integration
- Implement the "Ralph Wiggum" persistent loop

## Files Created

- `AI_Employee_Vault/Dashboard.md` - Main dashboard
- `AI_Employee_Vault/Company_Handbook.md` - Operating guidelines
- `AI_Employee_Vault/Business_Goals.md` - Business objectives
- `AI_Employee_Vault/Inbox/` - Inbox directory
- `AI_Employee_Vault/Needs_Action/` - Action items directory
- `AI_Employee_Vault/Done/` - Completed tasks directory
- `filesystem_watcher.py` - File monitoring system
- `orchestrator.py` - System coordinator
- `vault_interactions.py` - Claude Code vault interactions
- `test_bronze_tier.py` - Bronze Tier verification

## Verification

The system has been verified to meet all Bronze Tier requirements through the test script. Run `python test_bronze_tier.py` to confirm all functionality is working correctly.