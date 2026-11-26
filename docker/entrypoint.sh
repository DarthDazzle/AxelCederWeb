#!/bin/sh
set -e # Exit immediately if a command exits with a non-zero status.

TARGET_DIR="/srv/repo"
REPO_URL="${GIT_REPO_URL}" # Use environment variable set during 'docker run'
GIT_BRANCH="${GIT_BRANCH:-main}" # Default to 'main' branch, can be overridden

# Check if the REPO_URL is provided
if [ -z "$REPO_URL" ]; then
  echo "Error: GIT_REPO_URL environment variable is not set."
  echo "Please set it when running the container, e.g., -e GIT_REPO_URL=https://your-repo-url"
  # Option 1: Exit if no repo URL is provided
  # exit 1
  # Option 2: Start nginx with whatever might be in the directory already
   echo "Attempting to start nginx with existing content..."
   exec "$@" # Execute the default command (nginx)
fi

# Navigate to the target directory
cd "$TARGET_DIR"

# Check if it's a git repository
if [ -d ".git" ]; then
  echo "Existing repository found. Pulling latest changes from branch '$GIT_BRANCH'..."
  git checkout "$GIT_BRANCH" # Ensure correct branch
  git pull origin "$GIT_BRANCH"
else
  # Check if directory is empty (or only contains lost+found)
  if [ -z "$(ls -A $TARGET_DIR)" ] || [ "$(ls -A $TARGET_DIR)" = "lost+found" ]; then
    echo "Target directory is empty. Cloning repository $REPO_URL (branch: $GIT_BRANCH)..."
    # Clone into the current directory
    git clone --branch "$GIT_BRANCH" --depth 1 "$REPO_URL" .
  else
    echo "Target directory is not empty and not a git repository. Starting server with existing content."
    # Decide what to do: error out, or just serve existing files?
    # Current behavior: Serve existing files.
  fi
fi

echo "Starting web server..."
# Execute the command passed as arguments to the script (CMD in Dockerfile)
exec "$@"