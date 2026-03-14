# Setup Guide

## Prerequisites
- Python 3.10 or higher
- At least 8GB RAM
- ~3GB free disk space

## Step 1: Install Ollama
Visit https://ollama.com and install for your OS.

## Step 2: Pull the Llama 3.2 Model
```bash
ollama pull llama3.2:3b
```

## Step 3: Create and Activate Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
```

## Step 4: Install Python Dependencies
```bash
pip install requests datasets
```

## Step 5: Make Sure Ollama is Running
Ollama starts automatically after install. Verify with:
```bash
ollama list
```

## Step 6: Run the Chatbot
```bash
python chatbot.py
```

Results are saved to `eval/results.md`. Open this file and replace all `TODO` values with manual scores (1–5).