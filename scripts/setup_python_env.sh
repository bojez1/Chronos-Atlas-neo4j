#!/bin/bash
set -e

# ==============================================================================
# Chronos Atlas: Local Python Environment Setup Script
# ------------------------------------------------------------------------------
# [cite_start]NOTE: The primary execution environment remains the Docker container (make up)[cite: 6].
# ==============================================================================

# --- Configuration ---
PYTHON_VERSION=3.11
VENV_NAME=chronosatlas-dev

echo "Starting local Python environment setup for Chronos Atlas..."

# --- 1. Check for Dependencies (pyenv, git) ---
# [cite_start]... (script logic remains the same) ... [cite: 6]

# --- 2. Install Python Version ---
# [cite_start]... (script logic remains the same) ... [cite: 6]

# --- 3. Create and Activate Virtual Environment ---
# [cite_start]... (script logic remains the same) ... [cite: 6]

# --- 4. Install Dependencies and Hooks ---
echo "Installing project dependencies from requirements.txt..."
source "$(pyenv prefix "$VENV_NAME")/bin/activate"
pip install -r requirements.txt

echo "Installing local pre-commit hooks..."
pre-commit install

echo "======================================================================"
echo "✅ Setup Complete: Local environment '$VENV_NAME' is ready."
echo "   Remember to use 'make up' and 'make neo4j-init' for the main Docker-First workflow."
echo "======================================================================"
