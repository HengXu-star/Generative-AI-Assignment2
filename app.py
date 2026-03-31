#!/usr/bin/env python3
"""Simple GenAI workflow prototype for customer support drafting."""

from __future__ import annotations

import argparse
import json
import os
import sys
import textwrap
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Any


BASE_DIR = Path(__file__).resolve().parent
EVAL_PATH = BASE_DIR / "eval_set.json"
OUTPUT_DIR = BASE_DIR / "outputs"

PROMPTS = {
    "v1": textwrap.dedent(
        """\
        You are a customer support assistant for an e-commerce company.
        Write an email reply to the customer based on the message and order context.
        Be polite, helpful, and professional.
        """
    ),
    "v2": textwrap.dedent(
        """\
        You are a customer support drafting assistant for an e-commerce company.
        Your job is to write a first-draft email for a human support agent.

        Rules:
        - Use only the facts in the customer message and context.
        - If information is missing, ask for it instead of guessing.
        - Do not promise refunds, replacements, or exceptions unless the context supports it.
        - Keep the tone calm, empathetic, and concise.
        - End with a clear next step.

        Return this structure:
        Subject:
        Response:
        Risk flags:
        """
    ),
    "v3": textwrap.dedent(
        """\
        You are a customer support drafting assistant for an e-commerce company.
        You are drafting for a human agent, not sending the final message yourself.

        Priorities:
        1. Stay fact-grounded. Use only the customer message and the provided context.
        2. Protect the business from over-promising. Never invent a refund, replacement, credit, shipping timeline, or policy exception.
        3. If the case involves threats, legal escalation, medical or safety concerns, mark it for human review.
        4. If key order details are missing, ask for the smallest amount of missing information needed.
        5. Keep the reply under 180 words and sound calm, respectful, and human.

        Output exactly in this format:
        Subject: <one short subject line>
        Response: <customer-facing draft>
        Risk flags: <none or a short comma-separated list>
        Human review needed: <yes or no>
        Reason: <one sentence>
        """
    ),
}


def load_eval_cases() -> list[dict[str, Any]]:
    with EVAL_PATH.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def get_case(case_id: str) -> dict[str, Any]:
    for case in load_eval_cases():
        if case["id"] == case_id:
            return case
    available = ", ".join(case["id"] for case in load_eval_cases())
    raise SystemExit(f"Unknown case '{case_id}'. Available cases: {available}")


def build_user_prompt(case: dict[str, Any]) -> str:
    return textwrap.dedent(
        f"""\
        Customer message:
        {case["customer_message"]}

        Order context:
        {json.dumps(case["context"], indent=2)}
        """
    )


def call_gemini(api_key: str, model: str, system_prompt: str, user_prompt: str) -> str:
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent?key={api_key}"
    )
    payload = {
        "systemInstruction": {
            "parts": [{"text": system_prompt}],
        },
        "contents": [
            {
                "role": "user",
                "parts": [{"text": user_prompt}],
            }
        ],
        "generationConfig": {
            "temperature": 0.3,
            "maxOutputTokens": 350,
        },
    }
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            raw = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        error_body = exc.read().decode("utf-8", errors="replace")
        raise SystemExit(f"Gemini API HTTP error {exc.code}: {error_body}") from exc
    except urllib.error.URLError as exc:
        raise SystemExit(f"Network error while calling Gemini API: {exc}") from exc

    data = json.loads(raw)
    candidates = data.get("candidates", [])
    if not candidates:
        raise SystemExit(f"No candidates returned by Gemini API: {json.dumps(data, indent=2)}")

    parts = candidates[0].get("content", {}).get("parts", [])
    text_parts = [part.get("text", "") for part in parts if "text" in part]
    if not text_parts:
        raise SystemExit(f"No text found in Gemini response: {json.dumps(data, indent=2)}")

    return "\n".join(text_parts).strip()


def save_output(case_id: str, prompt_version: str, model: str, output_text: str) -> Path:
    OUTPUT_DIR.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path = OUTPUT_DIR / f"{timestamp}_{case_id}_{prompt_version}.txt"
    body = textwrap.dedent(
        f"""\
        case_id: {case_id}
        prompt_version: {prompt_version}
        model: {model}

        {output_text}
        """
    )
    out_path.write_text(body, encoding="utf-8")
    return out_path


def print_result(case: dict[str, Any], prompt_version: str, model: str, output_text: str, out_path: Path) -> None:
    print("=" * 72)
    print(f"CASE: {case['id']} ({case['label']})")
    print(f"PROMPT VERSION: {prompt_version}")
    print(f"MODEL: {model}")
    print("-" * 72)
    print("EXPECTED BEHAVIOR:")
    print(case["good_output_should"])
    print("-" * 72)
    print("MODEL OUTPUT:")
    print(output_text)
    print("-" * 72)
    print(f"Saved to: {out_path}")
    print("=" * 72)


def run_case(case: dict[str, Any], prompt_version: str, model: str, api_key: str) -> None:
    system_prompt = PROMPTS[prompt_version]
    user_prompt = build_user_prompt(case)
    output_text = call_gemini(api_key, model, system_prompt, user_prompt)
    out_path = save_output(case["id"], prompt_version, model, output_text)
    print_result(case, prompt_version, model, output_text, out_path)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run a simple Gemini-powered customer support drafting workflow."
    )
    parser.add_argument(
        "--case",
        help="Case ID from eval_set.json to run.",
    )
    parser.add_argument(
        "--run-eval",
        action="store_true",
        help="Run every case in eval_set.json.",
    )
    parser.add_argument(
        "--prompt-version",
        choices=sorted(PROMPTS),
        default="v3",
        help="Which prompt version to use.",
    )
    parser.add_argument(
        "--model",
        default="gemini-2.0-flash",
        help="Gemini model name.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise SystemExit("Missing GEMINI_API_KEY environment variable.")

    if args.run_eval:
        for case in load_eval_cases():
            run_case(case, args.prompt_version, args.model, api_key)
        return

    if not args.case:
        raise SystemExit("Provide --case CASE_ID or use --run-eval.")

    run_case(get_case(args.case), args.prompt_version, args.model, api_key)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit("Interrupted by user.")
