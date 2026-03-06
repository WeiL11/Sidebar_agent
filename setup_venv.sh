#!/bin/bash

# Ensure script stops on first error
set -e

echo "========================================="
echo "  Google Cloud ADK Backend Setup Script  "
echo "========================================="
echo ""

# Prompt for the GCP Project ID
read -p "Enter your Google Cloud Project ID: " PROJECT_ID

if [ -z "$PROJECT_ID" ]; then
    echo "❌ Error: Project ID cannot be empty."
    exit 1
fi

echo "✅ Setting active Google Cloud project to: $PROJECT_ID"
gcloud config set project "$PROJECT_ID"

echo "✅ Creating Python Virtual Environment (.venv)..."
python3 -m venv .venv

echo "✅ Activating virtual environment and installing dependencies..."
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo ""
echo "========================================="
echo "🎉 Setup complete! Virtual environment created."
echo "Your project is set to: $PROJECT_ID"
echo "To activate this environment manually in the future, run:"
echo "👉 source .venv/bin/activate"
echo "========================================="
