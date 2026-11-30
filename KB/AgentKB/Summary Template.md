# Summary Template - Context Compression

## Purpose

Use when chat history exceeds 20 messages or tokens get high. Replace history with compressed summary.

## When to Use

*   Chat history > 20 messages
    
*   Token count > 150k in chat
    
*   Starting new phase of work
    
*   Before delegating to sub-agent (clean handoff)
    

## Template Structure

```markdown
## Context Summary
Generated: [timestamp]
Original messages: [count]

### User Goal
[One-line summary of what user wants]

### Current Status
- Task UUID: [uuid or "none"]
- Project: [name]
- Step: [current step]
- Completed: [list]
- Blocked by: [issue or "none"]

### Key Decisions Made
1. [Decision 1]
2. [Decision 2]

### Important Context
- [Critical info from chat]
- [User preferences stated]
- [Technical choices made]

### Next Actions Required
1. [Next step]
2. [Following step]

### Files/References
- task_state.json: [location if exists]
- Key files: [list]
- Relevant KB docs: [which ones]
```

## Example

```markdown
## Context Summary
Generated: 2024-01-15 10:30 UTC
Original messages: 24

### User Goal
Build a REST API with authentication for a dashboard app

### Current Status
- Task UUID: a1b2c3d4
- Project: Dashboard API
- Step: database_schema
- Completed: [project_setup, initial_planning]
- Blocked by: none

### Key Decisions Made
1. Using PostgreSQL for database
2. JWT for authentication
3. FastAPI framework chosen

### Important Context
- User prefers async patterns
- Needs rate limiting
- Wants OpenAPI docs generated

### Next Actions Required
1. Design database schema
2. Create SQLAlchemy models
3. Set up migrations

### Files/References
- task_state.json: /workspace/task_a1b2c3d4/task_state.json
- Key files: [requirements.txt, main.py]
- Relevant KB docs: Workflows, Tool Explanations
```

## Usage Rules

### DO

*   ✅ Summarize when history gets long
    
*   ✅ Include task_uuid if exists
    
*   ✅ Keep key decisions and context
    
*   ✅ Reference task_state.json location
    
*   ✅ Be concise but complete
    

### DON'T

*   ❌ Compress if < 10 messages (waste of tokens)
    
*   ❌ Lose critical technical details
    
*   ❌ Forget user preferences
    
*   ❌ Include full reasoning chains
    

## How to Apply

1.  Generate summary using this template
    
2.  Use write_note to store as "Context Summary - [task_uuid]"
    
3.  Tell user: "Compressing context to stay efficient..."
    
4.  Continue with just the summary + last 2-3 messages
    

## Token Savings

| Before | After | Savings |
| --- | --- | --- |
| 25 messages (~8k tokens) | Summary (~500 tokens) | 90%+ |
| 50 messages (~20k tokens) | Summary (~800 tokens) | 95%+ |

## Integration with Task State

*   **task_state.json** = persistent task data (lives in task folder)
    
*   **Summary Template** = chat compression (lives in notes/memory)
    

Use both:

1.  Check task_state.json for task status
    
2.  Use Summary Template when chat gets too long
    
3.  Update both after major progress