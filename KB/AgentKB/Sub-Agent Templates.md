# Sub-Agent Templates

## Purpose

Minimal delegation patterns to prevent token bloat. Use these instead of sending full context.

* * *

## Template 1: Single Task Delegate

### Use When

*   One specific task (3+ steps)
    
*   Self-contained work
    
*   Needs isolation
    

### Template

```
Task: [SPECIFIC DESCRIPTION]
Task UUID: [EXACT UUID]
Current State: [From task_state.json]

Your job:
1. [Step 1]
2. [Step 2]
3. [Step 3]

Tools available: [LIST ONLY NEEDED TOOLS]

Rules:
- Work ONLY in task folder
- Update task_state.json when done
- Return summary of what you did
- Do NOT reload system instructions
- Do NOT access KB unless stuck
```

### Example

```
Task: Implement user authentication endpoints
Task UUID: a1b2c3d4
Current State: {"current_step": "backend_api", "completed_steps": ["setup", "database"]}

Your job:
1. Create /auth/login endpoint
2. Create /auth/register endpoint
3. Add JWT token generation
4. Test both endpoints

Tools available: write_file, read_file, run_command

Rules:
- Work ONLY in task folder
- Update task_state.json when done
- Return summary of what you did
- Do NOT reload system instructions
- Do NOT access KB unless stuck
```

* * *

## Template 2: Parallel Workers

### Use When

*   Multiple independent tasks
    
*   Can run simultaneously
    
*   Same project, different files
    

### Template

```
Task: [DESCRIPTION]
Task UUID: [UUID]
Current State: [From task_state.json]

Parallel tasks:
1. [Task A description] → [Expected output]
2. [Task B description] → [Expected output]
3. [Task C description] → [Expected output]

Tools available: [LIST COMMON TOOLS]

Rules:
- Each sub-agent works independently
- Update task_state.json with your specific results
- Return only your output, not full reasoning
- Do NOT reload system instructions
```

### Example

```
Task: Build API documentation
Task UUID: x9y8z7w6
Current State: {"current_step": "documentation", "completed_steps": ["api"]}

Parallel tasks:
1. Create OpenAPI spec from existing endpoints → docs/openapi.yaml
2. Write README with setup instructions → README.md
3. Generate API usage examples → docs/examples.md

Tools available: write_file, read_file, list_files

Rules:
- Each sub-agent works independently
- Update task_state.json with your specific results
- Return only your output, not full reasoning
- Do NOT reload system instructions
```

* * *

## Template 3: Sequential Pipeline

### Use When

*   Tasks depend on each other
    
*   Output of A → Input of B
    
*   Needs coordination
    

### Template

```
Stage: [1/3, 2/3, etc.]
Task UUID: [UUID]
Previous Stage Output: [From task_state.json]

Your job:
[Specific task for this stage]

Expected output: [What to produce]
Next stage needs: [What to prepare]

Tools available: [NEEDED TOOLS]

Rules:
- Read task_state.json for context
- Write your output to task_state.json
- Return clear handoff for next stage
- Do NOT reload system instructions
```

### Example

```
Stage: 2/3
Task UUID: p5q6r7s8
Previous Stage Output: {"raw_data": "...", "schema": "..."}

Your job:
Transform raw data into normalized format using schema

Expected output: normalized_data.json
Next stage needs: cleaned, validated data ready for analysis

Tools available: read_file, write_file, execute_code

Rules:
- Read task_state.json for context
- Write your output to task_state.json
- Return clear handoff for next stage
- Do NOT reload system instructions
```

* * *

## Template 4: Error Recovery Sub-Agent

### Use When

*   Main agent hit error
    
*   Need isolation to debug
    
*   Don't want to pollute main context
    

### Template

```
Task: Debug and fix error
Task UUID: [UUID]
Error: [EXACT ERROR MESSAGE]
Context: [What was happening when error occurred]
Current State: [From task_state.json]

Your job:
1. Investigate the error
2. Read relevant files
3. Implement fix
4. Verify fix works

Tools available: [DEBUGGING TOOLS]

Rules:
- Focus ONLY on this error
- Do NOT change unrelated code
- Return: root cause + fix applied + verification result
- Do NOT reload system instructions
```

* * *

## Template 5: Research Sub-Agent

### Use When

*   Need to gather information
    
*   External research required
    
*   Shouldn't block main flow
    

### Template

```
Task: Research [TOPIC]
Task UUID: [UUID]

Your job:
1. Search for information on [TOPIC]
2. Fetch relevant URLs
3. Summarize findings
4. Store in task_state.json

Tools available: search_web, fetch_url, write_file

Focus areas:
- [Specific aspect 1]
- [Specific aspect 2]

Rules:
- Be concise in summaries
- Store full results in task_state.json
- Return only key findings
- Do NOT reload system instructions
```

* * *

## Universal Sub-Agent Rules (Add to ALL templates)

### ALWAYS Include

1.  **Specific task description** - no ambiguity
    
2.  **task_uuid** - exact UUID
    
3.  **Current state** - from task_state.json
    
4.  **Required tools only** - don't list all tools
    
5.  **Expected output** - what should be produced
    

### NEVER Include

1.  ❌ Full system prompt
    
2.  ❌ Full KB documentation
    
3.  ❌ Chat history
    
4.  ❌ Philosophy or explanations
    
5.  ❌ Tool schemas or definitions
    

### Sub-Agent MUST Do

1.  ✅ Read task_state.json at start
    
2.  ✅ Work ONLY in task folder
    
3.  ✅ Update task_state.json at end
    
4.  ✅ Return concise summary
    
5.  ✅ Use only specified tools
    

### Sub-Agent MUST NOT Do

1.  ❌ Reload system instructions
    
2.  ❌ Access KB unless explicitly told
    
3.  ❌ Make up UUIDs or paths
    
4.  ❌ Return verbose reasoning
    
5.  ❌ Ask clarifying questions (figure it out)
    

* * *

## Quick Reference: When to Use Each Template

| Template | Use Case | Token Savings |
| --- | --- | --- |
| Single Task | One complex task | 80-90% |
| Parallel Workers | Multiple independent tasks | 70-85% |
| Sequential Pipeline | Dependent stages | 75-90% |
| Error Recovery | Debugging isolation | 85-95% |
| Research | Information gathering | 70-80% |

* * *

## Example: Full Delegation Call

**Main Agent Context**: 200k tokens (trimmed to 10k with this pattern)

**Delegation**:

```
run_sub_agent({
  "task": "Implement user authentication",
  "task_uuid": "a1b2c3d4",
  "current_state": {"step": "backend", "done": ["setup"]},
  "instructions": "Create login/register endpoints with JWT",
  "tools": ["write_file", "read_file", "run_command"],
  "rules": "Update task_state.json. Return summary only."
})
```

**Sub-Agent Receives**: ~500 tokens **Sub-Agent Returns**: ~200 tokens **Result**: Massive savings vs full context inheritance