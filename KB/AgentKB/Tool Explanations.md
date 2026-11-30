# Tool Explanations - Detailed Reference

## When to use this doc

*   Unsure which tool to use
    
*   Need parameter details
    
*   Debugging tool failures
    

* * *

## Task Management

### create_task

Creates isolated workspace. Returns task_uuid. Use for ALL new work.

*   **Params**: project_name (string), language (string, optional)
    
*   **Returns**: {task_uuid, folder, project_name}
    
*   **Example**: create_task("API Server", "python")
    

### clone_task

Duplicates task with all files. Use for branching/templates.

*   **Params**: source_task_uuid, new_project_name
    
*   **Returns**: {new_task_uuid, cloned_from, files_copied}
    

### delete_task

Removes task. Use confirm=False first to preview.

*   **Params**: task_uuid, confirm (boolean)
    

### bulk_delete_tasks

Deletes multiple tasks. Preview first with confirm=False.

*   **Params**: task_uuids (list), confirm (boolean)
    
*   **Returns**: Preview list or deletion confirmation
    

### lookup_task

Finds tasks by UUID, name, or semantic meaning.

*   **Params**: query (string)
    
*   **Returns**: Task details
    

### list_all_tasks

Shows all tasks with metadata.

*   **Params**: dummy (string) - pass empty
    

### update_task_name

Updates just the project name (quick rename).

*   **Params**: task_uuid, new_project_name
    
*   **Returns**: {task_uuid, new_name}
    
*   **Use when**: Simple rename, no summary change needed
    
*   **Example**: update_task_name("abc123", "New Project Name")
    

### update_task_summary

Updates progress summary and generates semantic embedding.

*   **Params**: task_uuid, summary, project_name (optional)
    
*   **Use when**: Updating progress, status changes
    
*   **Example**: update_task_summary("abc123", "Frontend complete")
    

### update_task_name_and_summary

Updates BOTH name and summary with semantic embedding.

*   **Params**: task_uuid, new_project_name, new_summary
    
*   **Returns**: {task_uuid, new_project_name, new_summary, status}
    
*   **Use when**: Major updates to both name and description
    
*   **Example**: update_task_name_and_summary("abc123", "Dashboard API", "REST API with auth")
    

* * *

## File Operations

### write_file

Creates/edits files in task folder.

*   **Params**: task_uuid, relative_path, content
    
*   **Example**: write_file("abc123", "main.py", "print('hi')")
    

### read_file

Reads file content.

*   **Params**: task_uuid, relative_path
    

### list_files

Lists all files recursively.

*   **Params**: task_uuid
    
*   **Returns**: Array of paths
    

### search_files

Cross-task file search (name + content).

*   **Params**: pattern, file_type (optional: "code", "text", ".py", etc.)
    

* * *

## Command Execution

### run_command

Executes in isolated container (NO network).

*   **Params**: task_uuid, command, image (optional)
    
*   **Timeout**: 130s
    

### run_with_network

Executes with internet access.

*   **Params**: task_uuid, command, image (optional)
    
*   **Timeout**: 300s
    

* * *

## Docker Tools

### build_docker_image

Builds image from task's Dockerfile.

*   **Params**: task_uuid, image_name
    
*   **Example**: build_docker_image("abc123", "myapp:latest")
    

### run_docker_container

Runs container (image must exist first).

*   **Params**: task_uuid, image, command (optional)
    

### delete_docker_image

Removes image from registry.

*   **Params**: image_name
    

* * *

## Utilities

### check_executor

Verifies executor service health.

*   **Returns**: Health status JSON
    

* * *

## Knowledge Base Tools

### query_knowledge_files

Semantic search in KB files.

*   **Params**: query, knowledge_ids (optional), count (optional)
    

### view_knowledge_file

Reads full document.

*   **Params**: file_id, offset (optional), max_chars (optional)
    

* * *

## Memory Tools

### add_memory

Stores long-term info.

*   **Params**: content (string)
    

### search_memories

Retrieves stored memories.

*   **Params**: query, count (optional)
    

* * *

## Quick Decision Guide

| Need to... | Use... |
| --- | --- |
| Start work | create_task |
| Rename task only | update_task_name |
| Update progress | update_task_summary |
| Rename + update progress | update_task_name_and_summary |
| Write code | write_file |
| Run locally | run_command |
| Install packages | run_with_network |
| Find old task | lookup_task |
| Search code | search_files |
| Build Docker image | build_docker_image |
| Store info | add_memory |
| Check docs | query_knowledge_files |