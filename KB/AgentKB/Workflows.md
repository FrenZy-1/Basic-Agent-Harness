# Workflows

## TASK STATE OBJECT PATTERN (CRITICAL)

### What is it?

Instead of relying on chat history, maintain structured state in the task folder.

### File Location

`task_state.json` in task root folder

### State Object Structure

```json
{
  "task_uuid": "abc123",
  "project_name": "My Project",
  "status": "in_progress",
  "current_step": "backend_api",
  "completed_steps": ["setup", "frontend", "database"],
  "next_steps": ["auth", "deployment"],
  "notes": "Auth system needs review",
  "files_created": ["src/main.py", "config.json"],
  "last_updated": "2024-01-15T10:30:00Z"
}
```

### When to Create State Object

*   IMMEDIATELY after create_task
    
*   BEFORE any complex operations
    
*   When task has 2+ steps
    

### When to Read State Object

*   AT START of any task-related operation
    
*   BEFORE making decisions about next steps
    
*   WHEN resuming work on existing task
    
*   WHEN delegating to sub-agents (pass current state)
    

### When to Update State Object

*   AFTER completing a step
    
*   WHEN discovering blockers or issues
    
*   BEFORE ending session
    
*   AFTER any file changes
    

### Workflow Steps with State Object

#### Starting New Task:

1.  **create_task** → Get task_uuid
    
2.  **write_file**(`task_uuid`, "task_state.json", initial_state)
    
3.  **write_file** → Create actual project files
    
4.  **update_task_summary** → Update DB record
    
5.  **read_file**(`task_uuid`, "task_state.json") → Verify state
    

#### Continuing Existing Task:

1.  **read_file**(`task_uuid`, "task_state.json") → Load current state
    
2.  **read_file** → Load relevant project files
    
3.  Do work...
    
4.  **write_file**(`task_uuid`, "task_state.json", updated_state)
    
5.  **update_task_summary** → Update progress
    

#### Delegating to Sub-Agent:

1.  **read_file**(`task_uuid`, "task_state.json") → Get current state
    
2.  **run_sub_agent** with:
    
    *   Task description
        
    *   task_uuid
        
    *   Current state from task_state.json
        
    *   Required tools only
        
3.  Sub-agent updates state and returns result
    
4.  **read_file**(`task_uuid`, "task_state.json") → Verify updates
    

* * *

## New Task Workflow (Standard)

1.  **create_task**(`project_name`, `language`) → Get task_uuid
    
2.  **write_file**(`task_uuid`, "task_state.json", initial_state) → Create state
    
3.  **write_file**(`task_uuid`, `path`, `content`) → Create project files
    
4.  **run_command** / **run_with_network** → Execute commands
    
5.  **Delegate if complex** → Use run_sub_agent with state context
    
6.  **write_file**(`task_uuid`, "task_state.json", updated_state) → Update state
    
7.  **update_task_summary** → Update task status in DB
    
8.  **(Optional)** search_notes / replace_note_content → Update docs
    

## Task Cloning Workflow

1.  **clone_task**(`source_task_uuid`, `new_project_name`) → Duplicate task
    
2.  Returns new_task_uuid with all files copied (including task_state.json)
    
3.  **read_file**(`new_task_uuid`, "task_state.json") → Review cloned state
    
4.  **write_file**(`new_task_uuid`, "task_state.json", updated_state) → Reset state for new work
    
5.  Use new task for branching work
    

## Bulk Task Management

1.  **list_all_tasks** → See all tasks
    
2.  **bulk_delete_tasks**(`task_uuids`, `confirm`=False) → Preview first
    
3.  **bulk_delete_tasks**(`task_uuids`, `confirm`=True) → Actually delete
    

## Task Search & Discovery

*   **lookup_task**(`query`) → Find by UUID, name, or semantic meaning
    
*   **search_files**(`pattern`, `file_type`) → Cross-task file search
    
*   **read_file**(`task_uuid`, "task_state.json") → Check individual task state
    

## Docker Workflow

1.  **write_file**(`task_uuid`, "Dockerfile", content) → Create Dockerfile
    
2.  **build_docker_image**(`task_uuid`, `image_name`) → Build image
    
3.  **run_docker_container**(`task_uuid`, `image_name`, `command`) → Run container
    
4.  **write_file**(`task_uuid`, "task_state.json", updated_state) → Record Docker info
    
5.  **delete_docker_image**(`image_name`) → Cleanup when done
    

## Complex Task Delegation

*   **When**: Task has 3+ steps OR is self-contained
    
*   **How**: Use run_sub_agent or run_parallel_sub_agents
    
*   **What to pass**:
    
    *   Minimal task description
        
    *   task_uuid
        
    *   Current state from task_state.json
        
    *   Specific instructions
        
*   **What NOT to pass**: Full system prompt, full KB, chat history
    

## Sub-Agent Context Rules

*   Pass ONLY: task description, task_uuid, current state, required tools
    
*   Sub-agents should NOT reload system instructions
    
*   Sub-agents should NOT access KB unless explicitly needed
    
*   Sub-agents should read and update task_state.json
    

## File Operations

*   All file tools require `task_uuid` parameter
    
*   Work inside `/workspace/task_{task_uuid}` folder
    
*   Relative paths only (no absolute paths)
    
*   Container context: ephemeral-full:latest default
    

## Command Execution

*   **run_command**: No network (isolated)
    
*   **run_with_network**: Internet access (bridge network)
    
*   Both require task_uuid for workspace context
    
*   Timeout: 130s (no network), 300s (with network)
    

## Git Workflow

*   Commit after meaningful changes
    
*   DO NOT run git config commands
    
*   Use run_command with git in task context
    
*   Update task_state.json after commits
    

## Decision Check

Before acting:

1.  What does user need?
    
2.  What do I know?
    
3.  Should I check task_state.json first?
    
4.  Should I delegate?
    
5.  What's my approach?
    
6.  What could go wrong?