import os
import subprocess
import json
import logging
import sys
from flask import Flask, request, jsonify

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# ==================== CONFIGURATION (env-driven) ====================
WORKSPACE_HOST_PATH = os.environ.get("WORKSPACE_HOST_PATH", "/workspace")
GITCONFIG_HOST_PATH = os.environ.get("GITCONFIG_HOST_PATH", "")  # optional
DEPS_CACHE_VOLUME = os.environ.get("DEPS_CACHE_VOLUME", "open-webui_deps_cache")
DEFAULT_IMAGE = os.environ.get("DEFAULT_EPHEMERAL_IMAGE", "ephemeral-full:latest")

@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "workspace_host_path": WORKSPACE_HOST_PATH,
        "default_image": DEFAULT_IMAGE
    })

@app.route("/execute", methods=["POST"])
def execute():
    data = request.json
    if not data:
        return jsonify({"error": "No JSON body"}), 400
    
    task_uuid = data.get("task_uuid")
    command = data.get("command")
    image = data.get("image", DEFAULT_IMAGE)
    network = data.get("network", "none")
    
    if not task_uuid or not command:
        return jsonify({"error": "Missing task_uuid or command"}), 400
    
    task_host_path = os.path.join(WORKSPACE_HOST_PATH, f"task_{task_uuid}")
    
    if not os.path.exists(task_host_path):
        return jsonify({"error": f"Task not found: {task_host_path}"}), 404
    
    # Build docker command
    docker_cmd = ["docker", "run", "--rm"]
    
    # Network mode
    if network == "none":
        docker_cmd.extend(["--network", "none"])
        logger.info(f"🔒 Isolated (no network): {command}")
    else:
        docker_cmd.extend(["--network", network])
        logger.info(f"🌐 Network enabled ({network}): {command}")
    
    # Volume mounts
    docker_cmd.extend([
        "-v", f"{task_host_path}:/work:rw",
        "-v", f"{DEPS_CACHE_VOLUME}:/work/.cache",
        "-w", "/work",
        "--env", "HOME=/work",
        "--env", "PIP_CACHE_DIR=/work/.cache/pip",
        "--env", "NPM_CONFIG_CACHE=/work/.cache/npm",
    ])

    # Optional gitconfig mount (only if the path is provided and exists)
    if GITCONFIG_HOST_PATH and os.path.exists(GITCONFIG_HOST_PATH):
        docker_cmd.extend(["-v", f"{GITCONFIG_HOST_PATH}:/work/.gitconfig:ro"])
    
    docker_cmd.extend([
        image,
        "sh", "-c", command
    ])
    
    try:
        result = subprocess.run(docker_cmd, capture_output=True, text=True, timeout=300)
        
        return jsonify({
            "returncode": result.returncode,
            "stdout": result.stdout[-2000:],
            "stderr": result.stderr[-1000:],
            "network_mode": network,
            "image_used": image
        })
        
    except subprocess.TimeoutExpired:
        return jsonify({"error": "Timeout", "returncode": -1}), 408
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/build_image", methods=["POST"])
def build_image():
    """Builds a Docker image from a task's Dockerfile"""
    data = request.json
    task_uuid = data.get("task_uuid")
    image_name = data.get("image_name", "user-task-image")
    
    logger.info(f"🔨 BUILD IMAGE REQUEST: task={task_uuid}, image={image_name}")
    
    task_host_path = os.path.join(WORKSPACE_HOST_PATH, f"task_{task_uuid}")
    
    if not os.path.exists(task_host_path):
        logger.error(f"❌ Task folder not found: {task_host_path}")
        return jsonify({"error": f"Task not found: {task_host_path}"}), 404
    
    host_dockerfile = os.path.join(task_host_path, "Dockerfile")
    if not os.path.exists(host_dockerfile):
        logger.error(f"❌ No Dockerfile found at {host_dockerfile}")
        return jsonify({"error": "Dockerfile not found in task folder"}), 404
    
    logger.info(f"📁 Building from: {host_dockerfile}")
    
    try:
        docker_cmd = [
            "docker", "build",
            "-t", image_name,
            "-f", host_dockerfile,
            task_host_path
        ]
        
        logger.info(f"🔧 Running: {' '.join(docker_cmd)}")
        
        result = subprocess.run(
            docker_cmd,
            capture_output=True,
            text=True,
            timeout=300
        )
        
        if result.returncode == 0:
            logger.info(f"✅ Image built successfully: {image_name}")
            return jsonify({
                "status": "success",
                "image": image_name,
                "stdout": result.stdout[-1000:] if len(result.stdout) > 1000 else result.stdout
            })
        else:
            logger.error(f"❌ Build failed: {result.stderr[:500]}")
            return jsonify({
                "error": "Docker build failed",
                "stderr": result.stderr[-2000:],
                "returncode": result.returncode
            }), 500
            
    except subprocess.TimeoutExpired:
        logger.error("⏱️ Build timed out")
        return jsonify({"error": "Build timed out"}), 408
    except Exception as e:
        logger.error(f"💥 Exception: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route("/run_docker", methods=["POST"])
def run_docker():
    """Spawns a sibling container via Docker CLI"""
    data = request.json
    task_uuid = data.get("task_uuid")
    image = data.get("image")
    command = data.get("command", "")
    network = data.get("network", "none")
    
    logger.info(f"🐳 DOCKER RUN REQUEST: task={task_uuid}, image={image}, network={network}")
    
    # Security: block dangerous flags
    dangerous = ["--privileged", "--volume /:", "--device", "--pid host", "--net host"]
    cmd_str = command or ""
    if any(d in cmd_str for d in dangerous):
        logger.error(f"🚫 Security violation: {command}")
        return jsonify({"error": "Dangerous flag blocked by security policy"}), 403
    
    # Check if image exists first
    image_check = subprocess.run(["docker", "images", "-q", image], capture_output=True, text=True)
    if not image_check.stdout.strip():
        logger.error(f"❌ Image '{image}' not found locally")
        return jsonify({
            "error": f"Image '{image}' not found. Please build it first using build_image endpoint.",
            "hint": f"Use build_image with image_name='{image}' first"
        }), 404
    
    task_host_path = os.path.join(WORKSPACE_HOST_PATH, f"task_{task_uuid}")
    if not os.path.exists(task_host_path):
        logger.error(f"❌ Task folder not found: {task_host_path}")
        return jsonify({"error": f"Task folder not found: {task_uuid}"}), 404

    docker_cmd = ["docker", "run", "--rm"]
    
    if network in ["bridge", "host", "none"]:
        docker_cmd.extend(["--network", network])
    else:
        docker_cmd.extend(["--network", "none"])
    
    docker_cmd.extend(["-v", f"{task_host_path}:/work:rw", "-w", "/work"])
    docker_cmd.extend(["--env", "HOME=/work"])
    
    if command:
        docker_cmd.extend([image, "sh", "-c", command])
    else:
        docker_cmd.extend([image])
    
    logger.info(f"🚀 Executing: {' '.join(docker_cmd)}")
    
    try:
        result = subprocess.run(docker_cmd, capture_output=True, text=True, timeout=300)
        
        logger.info(f"✅ Container exited with returncode: {result.returncode}")
        if result.returncode != 0:
            logger.warning(f"⚠️ stderr: {result.stderr[:200]}")
        
        return jsonify({
            "returncode": result.returncode,
            "stdout": result.stdout[-2000:] if len(result.stdout) > 2000 else result.stdout,
            "stderr": result.stderr[-1000:] if len(result.stderr) > 1000 else result.stderr
        })
        
    except subprocess.TimeoutExpired:
        logger.error("⏱️ Container timed out")
        return jsonify({"error": "Container execution timed out"}), 408
    except Exception as e:
        logger.error(f"💥 Exception: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route("/delete_image", methods=["POST"])
def delete_image():
    """Deletes a Docker image from the local registry"""
    data = request.json
    image_name = data.get("image_name")
    
    if not image_name:
        return jsonify({"error": "image_name required"}), 400
    
    logger.info(f"🗑️ DELETE IMAGE REQUEST: {image_name}")
    
    try:
        result = subprocess.run(
            ["docker", "rmi", image_name],
            capture_output=True, text=True, timeout=60
        )
        
        if result.returncode == 0:
            logger.info(f"✅ Image deleted: {image_name}")
            return jsonify({
                "status": "deleted",
                "image": image_name,
                "stdout": result.stdout
            })
        else:
            logger.warning(f"⚠️ Delete returned: {result.stderr}")
            return jsonify({
                "status": "not_found_or_error",
                "image": image_name,
                "stderr": result.stderr
            }), 404
            
    except Exception as e:
        logger.error(f"💥 Exception: {str(e)}")
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    logger.info("=" * 50)
    logger.info("Executor starting on port 5000")
    logger.info(f"WORKSPACE_HOST_PATH = {WORKSPACE_HOST_PATH}")
    logger.info(f"Default ephemeral image: {DEFAULT_IMAGE}")
    logger.info("=" * 50)
    app.run(host="0.0.0.0", port=5000, debug=False)

