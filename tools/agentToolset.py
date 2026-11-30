"""
title: Agent Harness Toolset
author: FrenZy_1
description: Isolated task management, sandboxed command execution and semantic search for Open WebUI agents
requirements: psycopg2-binary, sentence-transformers, requests
version: 0.2.0
licence: MIT
"""

import os
import uuid
import json
import shutil
import requests
import psycopg2
from pydantic import BaseModel, Field
from typing import Optional
from sentence_transformers import SentenceTransformer


class Tools:
    def __init__(self):
        self.valves = self.Valves()

    class Valves(BaseModel):
        db_url: str = Field(
            default="postgresql://agent:agentpass@localhost:5432/agentdb",
            description="PostgreSQL connection string (with pgvector)"
        )
        workspace_root: str = Field(
            default="/workspace",
            description="Root path of the shared workspace volume inside the Open WebUI container"
        )
        executor_url: str = Field(
            default="http://localhost:5000",
            description="URL of the agent-executor service"
        )
        default_image: str = Field(
            default="ephemeral-full:latest",
            description="Default Docker image used for command execution"
        )

    # ==================== TASK MANAGEMENT ====================

    def create_task(self, project_name: str, language: str = "general") -> str:
        """
        Creates a new isolated task folder.
        language is optional (default: general).
        """
        task_uuid = str(uuid.uuid4())[:8]
        folder_path = os.path.join(self.valves.workspace_root, f"task_{task_uuid}")

        os.makedirs(folder_path, exist_ok=True)

        try:
            conn = psycopg2.connect(self.valves.db_url)
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO tasks (uuid, folder_path, project_name, language, summary) VALUES (%s, %s, %s, %s, %s)",
                (task_uuid, folder_path, project_name, language, "Created"),
            )
            conn.commit()
            cur.close()
            conn.close()

            return json.dumps(
                {
                    "task_uuid": task_uuid,
                    "folder": folder_path,
                    "project_name": project_name,
                }
            )
        except Exception as e:
            return json.dumps({"error": str(e)})

    def clone_task(self, source_task_uuid: str, new_project_name: str) -> str:
        """Clone an existing task's files to a new task."""
        try:
            source_folder = os.path.join(self.valves.workspace_root, f"task_{source_task_uuid}")
            if not os.path.exists(source_folder):
                return json.dumps({"error": "Source task not found"})

            new_task_result = self.create_task(new_project_name)
            new_task_data = json.loads(new_task_result)
            if "error" in new_task_data:
                return new_task_result

            new_task_uuid = new_task_data["task_uuid"]
            new_folder = os.path.join(self.valves.workspace_root, f"task_{new_task_uuid}")

            if os.path.exists(source_folder):
                shutil.copytree(source_folder, new_folder, dirs_exist_ok=True)
                self.update_task_summary(new_task_uuid, f"Cloned from {source_task_uuid}")

                return json.dumps(
                    {
                        "new_task_uuid": new_task_uuid,
                        "cloned_from": source_task_uuid,
                        "files_copied": len(os.listdir(new_folder)),
                    }
                )
            else:
                return json.dumps({"error": "Source folder not found"})

        except Exception as e:
            return json.dumps({"error": str(e)})

    def bulk_delete_tasks(self, task_uuids: list, confirm: bool = False) -> str:
        """
        Deletes multiple tasks in a single operation.
        Expects a list of UUIDs.
        """
        if not confirm:
            try:
                conn = psycopg2.connect(self.valves.db_url)
                cur = conn.cursor()
                cur.execute(
                    "SELECT uuid, project_name, summary FROM tasks WHERE uuid = ANY(%s)",
                    (task_uuids,),
                )
                rows = cur.fetchall()
                cur.close()
                conn.close()
                return json.dumps(
                    {
                        "message": f"Found {len(rows)} tasks to delete. Use confirm=True to proceed.",
                        "tasks": [
                            {"uuid": r[0], "project_name": r[1], "summary": r[2]}
                            for r in rows
                        ],
                    }
                )
            except Exception as e:
                return json.dumps({"error": str(e)})

        try:
            conn = psycopg2.connect(self.valves.db_url)
            cur = conn.cursor()
            cur.execute("DELETE FROM tasks WHERE uuid = ANY(%s)", [task_uuids])
            conn.commit()

            deleted_count = 0
            for u in task_uuids:
                folder_path = os.path.join(self.valves.workspace_root, f"task_{u}")
                if os.path.exists(folder_path):
                    shutil.rmtree(folder_path)
                    deleted_count += 1

            cur.close()
            conn.close()
            return json.dumps(
                {
                    "message": f"Successfully deleted {deleted_count}/{len(task_uuids)} tasks"
                }
            )
        except Exception as e:
            return json.dumps({"error": str(e)})

    def delete_task(self, task_uuid: str, confirm: bool = False) -> str:
        """Delete a single task (use bulk_delete_tasks for multiple)."""
        return self.bulk_delete_tasks([task_uuid], confirm)

    # ==================== FILE OPERATIONS ====================

    def write_file(self, task_uuid: str, relative_path: str, content: str) -> str:
        folder_path = os.path.join(self.valves.workspace_root, f"task_{task_uuid}")

        if not os.path.exists(folder_path):
            return json.dumps({"error": "Task folder not found"})

        file_path = os.path.join(folder_path, relative_path)
        os.makedirs(os.path.dirname(file_path), exist_ok=True)

        try:
            with open(file_path, "w") as f:
                f.write(content)
            return json.dumps({"status": "SUCCESS", "file": relative_path})
        except Exception as e:
            return json.dumps({"error": str(e)})

    def read_file(self, task_uuid: str, relative_path: str) -> str:
        folder_path = os.path.join(self.valves.workspace_root, f"task_{task_uuid}")
        file_path = os.path.join(folder_path, relative_path)

        if not os.path.exists(file_path):
            return json.dumps({"error": "File not found"})

        try:
            with open(file_path, "r") as f:
                return json.dumps({"content": f.read()})
        except Exception as e:
            return json.dumps({"error": str(e)})

    def list_files(self, task_uuid: str) -> str:
        folder_path = os.path.join(self.valves.workspace_root, f"task_{task_uuid}")
        if not os.path.exists(folder_path):
            return json.dumps({"error": "Folder not found"})

        files = []
        for root, _, filenames in os.walk(folder_path):
            for f in filenames:
                files.append(os.path.relpath(os.path.join(root, f), folder_path))
        return json.dumps({"files": files})

    # ==================== COMMAND EXECUTION ====================

    def run_command(
        self, task_uuid: str, command: str, image: str = None
    ) -> str:
        """
        Execute command in isolated container (no network).
        image: specify container image (defaults to valve setting)
        """
        image = image or self.valves.default_image
        try:
            resp = requests.post(
                f"{self.valves.executor_url}/execute",
                json={
                    "task_uuid": task_uuid,
                    "command": command,
                    "network": "none",
                    "image": image,
                },
                timeout=130,
            )
            return json.dumps(resp.json())
        except Exception as e:
            return json.dumps({"error": str(e)})

    def run_with_network(
        self, task_uuid: str, command: str, image: str = None
    ) -> str:
        """
        Execute command with network access.
        """
        image = image or self.valves.default_image
        try:
            resp = requests.post(
                f"{self.valves.executor_url}/execute",
                json={
                    "task_uuid": task_uuid,
                    "command": command,
                    "network": "bridge",
                    "image": image,
                },
                timeout=300,
            )
            return json.dumps(resp.json())
        except Exception as e:
            return json.dumps({"error": str(e)})

    # ====================== DOCKER TOOLS ======================

    def build_docker_image(self, task_uuid: str, image_name: str) -> str:
        """Build a Docker image from the task's Dockerfile"""
        try:
            resp = requests.post(
                f"{self.valves.executor_url}/build_image",
                json={"task_uuid": task_uuid, "image_name": image_name},
                timeout=300,
            )
            return json.dumps(resp.json())
        except Exception as e:
            return json.dumps({"error": str(e)})

    def run_docker_container(
        self, task_uuid: str, image: str, command: str = ""
    ) -> str:
        """Runs a Docker container (image must exist first - use build_docker_image)"""
        try:
            resp = requests.post(
                f"{self.valves.executor_url}/run_docker",
                json={
                    "task_uuid": task_uuid,
                    "image": image,
                    "command": command,
                    "network": "bridge",
                },
                timeout=300,
            )
            return json.dumps(resp.json())
        except Exception as e:
            return json.dumps({"error": str(e)})

    def delete_docker_image(self, image_name: str) -> str:
        """Delete a Docker image from the local registry"""
        try:
            resp = requests.post(
                f"{self.valves.executor_url}/delete_image",
                json={"image_name": image_name},
                timeout=300,
            )
            return json.dumps(resp.json())
        except Exception as e:
            return json.dumps({"error": str(e)})

    # ==================== DATABASE & SEARCH ====================

    def update_task_name(self, task_uuid: str, new_project_name: str) -> str:
        """Update just the project name without touching files."""
        try:
            conn = psycopg2.connect(self.valves.db_url)
            cur = conn.cursor()
            cur.execute(
                "UPDATE tasks SET project_name = %s WHERE uuid = %s",
                (new_project_name, task_uuid),
            )
            conn.commit()
            cur.close()
            conn.close()
            return json.dumps({"task_uuid": task_uuid, "new_name": new_project_name})
        except Exception as e:
            return json.dumps({"error": str(e)})

    def update_task_summary(
        self, task_uuid: str, summary: str, project_name: str = ""
    ) -> str:
        """Updates summary and generates semantic embedding for search."""
        try:
            model = SentenceTransformer("all-MiniLM-L6-v2")
            text_to_embed = f"{project_name} {summary}".strip()
            embedding = model.encode(text_to_embed).tolist()

            conn = psycopg2.connect(self.valves.db_url)
            cur = conn.cursor()

            cur.execute(
                "UPDATE tasks SET summary = %s, embedding = %s WHERE uuid = %s",
                (summary, json.dumps(embedding), task_uuid),
            )

            conn.commit()
            cur.close()
            conn.close()
            return "Summary updated with semantic embedding"
        except Exception as e:
            return json.dumps({"error": str(e)})

    def update_task_name_and_summary(
        self, task_uuid: str, new_project_name: str, new_summary: str
    ) -> str:
        """Update both project name and summary with semantic embedding."""
        try:
            model = SentenceTransformer("all-MiniLM-L6-v2")
            text_to_embed = f"{new_project_name} {new_summary}".strip()
            embedding = model.encode(text_to_embed).tolist()

            conn = psycopg2.connect(self.valves.db_url)
            cur = conn.cursor()

            cur.execute(
                "UPDATE tasks SET project_name = %s, summary = %s, embedding = %s WHERE uuid = %s",
                (new_project_name, new_summary, json.dumps(embedding), task_uuid),
            )

            if cur.rowcount == 0:
                conn.close()
                return json.dumps({"error": "Task not found"})

            conn.commit()
            cur.close()
            conn.close()

            return json.dumps(
                {
                    "task_uuid": task_uuid,
                    "new_project_name": new_project_name,
                    "new_summary": new_summary,
                    "status": "updated",
                }
            )

        except Exception as e:
            return json.dumps({"error": str(e)})

    def lookup_task(self, query: str) -> str:
        """Find task by UUID, name, description, or semantic meaning."""
        try:
            model = SentenceTransformer("all-MiniLM-L6-v2")
            query_embedding = model.encode(query).tolist()

            conn = psycopg2.connect(self.valves.db_url)
            cur = conn.cursor()

            # Exact match first
            cur.execute(
                "SELECT uuid, folder_path, project_name, summary FROM tasks WHERE uuid = %s OR project_name ILIKE %s",
                (query, f"%{query}%"),
            )
            row = cur.fetchone()

            if not row:
                cur.execute(
                    """SELECT uuid, folder_path, project_name, summary,
                       1 - (embedding <=> %s::vector) as similarity
                       FROM tasks
                       WHERE embedding IS NOT NULL
                       ORDER BY embedding <=> %s::vector
                       LIMIT 1""",
                    (json.dumps(query_embedding), json.dumps(query_embedding))
                )
                row = cur.fetchone()

            cur.close()
            conn.close()

            if row:
                return json.dumps(
                    {
                        "task_uuid": row[0],
                        "folder": row[1],
                        "project_name": row[2],
                        "summary": row[3],
                    }
                )
            return json.dumps({"error": "No matching task found"})
        except Exception as e:
            return json.dumps({"error": str(e)})

    def search_files(self, pattern: str, file_type: str = "") -> str:
        """Search for files across all tasks in the workspace."""
        try:
            results = []
            pattern_lower = pattern.lower()

            file_type_map = {
                "code": [".py", ".js", ".ts", ".java", ".go", ".rs", ".c", ".cpp", ".h", ".html", ".css", ".php", ".swift"],
                "text": [".txt", ".md", ".rst", ".log"],
                "config": [".json", ".yaml", ".yml", ".ini", ".toml", ".conf"],
                "doc": [".doc", ".docx", ".pdf", ".odt"],
            }

            if not os.path.exists(self.valves.workspace_root):
                return json.dumps({"error": "Workspace not found"})

            task_folders = [
                f for f in os.listdir(self.valves.workspace_root) if f.startswith("task_")
            ]

            for task_folder in task_folders:
                task_uuid = task_folder.replace("task_", "")
                folder_path = os.path.join(self.valves.workspace_root, task_folder)

                if not os.path.isdir(folder_path):
                    continue

                for root, dirs, files in os.walk(folder_path):
                    for filename in files:
                        file_path = os.path.join(root, filename)
                        rel_path = os.path.relpath(file_path, folder_path)

                        skip = False
                        if file_type:
                            if file_type in file_type_map:
                                if not filename.endswith(tuple(file_type_map[file_type])):
                                    skip = True
                            else:
                                if not filename.endswith(file_type):
                                    skip = True

                        if skip:
                            continue

                        found = False
                        if pattern_lower in filename.lower():
                            found = True

                        try:
                            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                                content = f.read()
                                if pattern_lower in content.lower():
                                    found = True
                        except:
                            pass

                        if found:
                            results.append(
                                {
                                    "task_uuid": task_uuid,
                                    "file_path": rel_path,
                                    "filename": filename,
                                }
                            )

            return json.dumps(
                {
                    "pattern": pattern,
                    "file_type": file_type,
                    "results_found": len(results),
                    "results": results,
                }
            )

        except Exception as e:
            return json.dumps({"error": str(e)})

    def list_all_tasks(self, dummy: str = "") -> str:
        """List all tasks"""
        try:
            conn = psycopg2.connect(self.valves.db_url)
            cur = conn.cursor()
            cur.execute(
                "SELECT uuid, project_name, summary, language FROM tasks ORDER BY updated_at DESC"
            )
            rows = cur.fetchall()
            cur.close()
            conn.close()
            return json.dumps(
                {
                    "tasks": [
                        {
                            "uuid": r[0],
                            "project_name": r[1],
                            "summary": r[2],
                            "language": r[3],
                        }
                        for r in rows
                    ]
                }
            )
        except Exception as e:
            return json.dumps({"error": str(e)})

    # ==================== UTILITIES ====================

    def check_executor(self) -> str:
        """Verify executor is alive."""
        try:
            resp = requests.get(f"{self.valves.executor_url}/health", timeout=5)
            return json.dumps(resp.json())
        except Exception as e:
            return json.dumps({"error": f"Executor unreachable: {str(e)}"})
