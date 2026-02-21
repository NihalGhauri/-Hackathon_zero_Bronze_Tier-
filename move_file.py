import shutil
from pathlib import Path

# Move the file from Inbox to Done
source = Path("AI_Employee_Vault/Inbox/test_task.md")
destination = Path("AI_Employee_Vault/Done/test_task.md")

if source.exists():
    destination.parent.mkdir(exist_ok=True)  # Ensure Done directory exists
    shutil.move(str(source), str(destination))
    print(f"Moved {source} to {destination}")
else:
    print(f"Source file does not exist: {source}")