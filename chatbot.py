import requests
import json
import os

# ──────────────────────────────────────────
# CONSTANTS
# ──────────────────────────────────────────
OLLAMA_ENDPOINT = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.2:3b"

# ──────────────────────────────────────────
# 20 E-COMMERCE QUERIES ADAPTED FROM UBUNTU DIALOGUE CORPUS
# Original Ubuntu queries were about Linux/tech support.
# These are rewritten for an e-commerce context.
# ──────────────────────────────────────────
QUERIES = [
    "My discount code is not working at checkout.",                         # Adapted from: "wifi driver not working after update"
    "How do I track the shipping status of my recent order?",              # Adapted from: "how do I check apache server logs"
    "I placed an order an hour ago. Can I change the delivery address?",   # Adapted from: "how do I change network settings"
    "Why was my payment declined even though my card is valid?",           # Adapted from: "why is my internet connection being refused"
    "I received the wrong item in my package. What should I do?",          # Adapted from: "I installed the wrong package, how do I remove it"
    "How do I cancel my order before it ships?",                           # Adapted from: "how do I stop a running process"
    "My account is locked and I cannot log in. How do I recover it?",      # Adapted from: "my system is locked, how do I get access"
    "I returned an item 10 days ago but haven't received a refund yet.",   # Adapted from: "I sent a request 10 days ago, no response"
    "Can I exchange a product for a different size?",                      # Adapted from: "can I replace a corrupted file with a backup"
    "How do I save my cart and come back to it later?",                    # Adapted from: "how do I save my session and resume it"
    "What payment methods do you accept?",                                 # Adapted from: "what protocols does your server support"
    "I accidentally created two accounts. How do I merge them?",           # Adapted from: "I have two conflicting installations, how to merge"
    "My order shows 'delivered' but I haven't received anything.",         # Adapted from: "the process says it's complete but nothing happened"
    "How do I apply a gift card to my order?",                             # Adapted from: "how do I mount an external drive"
    "Can I buy an item now and pick it up from a store?",                  # Adapted from: "can I run a remote job locally"
    "Why is my wishlist empty after I logged back in?",                    # Adapted from: "why did my configuration reset after reboot"
    "How do I unsubscribe from your promotional emails?",                  # Adapted from: "how do I disable auto-updates"
    "Is my personal and payment information secure on your site?",         # Adapted from: "is my data encrypted on this server"
    "I was charged twice for the same order. What should I do?",           # Adapted from: "the same process ran twice and used double the memory"
    "Do you offer international shipping and what are the charges?",       # Adapted from: "can I connect to a remote server from another country"
]

# ──────────────────────────────────────────
# FUNCTION: Load a prompt template from file
# ──────────────────────────────────────────
def load_template(filepath):
    """Reads a prompt template file and returns its content as a string."""
    with open(filepath, "r") as f:
        return f.read()

# ──────────────────────────────────────────
# FUNCTION: Call the Ollama API
# ──────────────────────────────────────────
def query_ollama(prompt):
    """
    Sends a prompt to the local Ollama server and returns the model's response.
    Returns an error string if the connection fails.
    """
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False  # Get the full response at once, not streamed
    }
    try:
        response = requests.post(OLLAMA_ENDPOINT, json=payload, timeout=120)
        response.raise_for_status()
        data = json.loads(response.text)
        return data.get("response", "").strip()
    except requests.exceptions.ConnectionError:
        return "ERROR: Cannot connect to Ollama. Make sure Ollama is running."
    except requests.exceptions.Timeout:
        return "ERROR: Request timed out. The model is taking too long."
    except requests.exceptions.RequestException as e:
        return f"ERROR: {e}"

# ──────────────────────────────────────────
# FUNCTION: Write the results table header
# ──────────────────────────────────────────
def write_header(file):
    """Writes the scoring rubric and table header to the results file."""
    file.write("# Evaluation Results\n\n")
    file.write("## Scoring Rubric\n\n")
    file.write("- **Relevance (1-5):** How well does the response address the customer's query? (1=Irrelevant, 5=Perfectly relevant)\n")
    file.write("- **Coherence (1-5):** Is the response grammatically correct and easy to understand? (1=Incoherent, 5=Flawless)\n")
    file.write("- **Helpfulness (1-5):** Does the response provide a useful, actionable answer? (1=Not helpful, 5=Very helpful)\n\n")
    file.write("---\n\n")
    file.write("## Results Table\n\n")
    file.write("| Query # | Customer Query | Prompting Method | Response | Relevance (1-5) | Coherence (1-5) | Helpfulness (1-5) |\n")
    file.write("|---------|---------------|-----------------|----------|-----------------|-----------------|-------------------|\n")

# ──────────────────────────────────────────
# MAIN SCRIPT
# ──────────────────────────────────────────
def main():
    # Load prompt templates
    zero_shot_template = load_template("prompts/zero_shot_template.txt")
    one_shot_template = load_template("prompts/one_shot_template.txt")

    # Ensure eval directory exists
    os.makedirs("eval", exist_ok=True)

    print(f"Starting evaluation of {len(QUERIES)} queries...")
    print(f"Using model: {MODEL_NAME}")
    print("-" * 50)

    with open("eval/results.md", "w") as results_file:
        write_header(results_file)

        for i, query in enumerate(QUERIES, start=1):
            print(f"\n[Query {i}/{len(QUERIES)}]: {query}")

            # ── ZERO-SHOT ──
            print("  → Running Zero-Shot...")
            zero_shot_prompt = zero_shot_template.replace("{query}", query)
            zero_shot_response = query_ollama(zero_shot_prompt)
            # Clean response for markdown table (remove newlines and pipe characters)
            zero_shot_clean = zero_shot_response.replace("\n", " ").replace("|", "\\|")
            print(f"  ✓ Zero-Shot response received ({len(zero_shot_response)} chars)")

            # ── ONE-SHOT ──
            print("  → Running One-Shot...")
            one_shot_prompt = one_shot_template.replace("{query}", query)
            one_shot_response = query_ollama(one_shot_prompt)
            one_shot_clean = one_shot_response.replace("\n", " ").replace("|", "\\|")
            print(f"  ✓ One-Shot response received ({len(one_shot_response)} chars)")

            # ── WRITE TO RESULTS TABLE ──
            # You will manually fill in the score columns (currently marked as TODO)
            query_clean = query.replace("|", "\\|")
            results_file.write(f"| {i} | {query_clean} | Zero-Shot | {zero_shot_clean} | TODO | TODO | TODO |\n")
            results_file.write(f"| {i} | {query_clean} | One-Shot  | {one_shot_clean}  | TODO | TODO | TODO |\n")

            # Flush after each query so results are saved even if script crashes
            results_file.flush()

    print("\n" + "=" * 50)
    print("✅ All queries processed!")
    print("📄 Results saved to: eval/results.md")
    print("📝 Next step: Open eval/results.md and replace TODO with your manual scores.")

if __name__ == "__main__":
    main()