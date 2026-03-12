from __future__ import annotations

import argparse
from pathlib import Path
from time import perf_counter

from paths import get_default_model_dir, load_session_state
from runtime.engine import LocalModelRuntime, RuntimeMessage

DEFAULT_PROMPT = "Solve 2x^2 - 5x - 3 = 0."
DEFAULT_REVIEW_PROMPT = "Review the candidate solution above and decide whether it is valid."
DEFAULT_SYSTEM_A = (
    "You are Planner. Solve the math problem in 2 short numbered steps and end with Final: <answer>."
)
DEFAULT_SYSTEM_B = (
    "You are Verifier. Check the candidate solution briefly. If correct, end with VERIFIED. "
    "Otherwise end with REVISE."
)


def _state_model_paths() -> tuple[Path, Path]:
    state = load_session_state()
    model_a = Path(str(state.get("model_a_path") or get_default_model_dir())).expanduser()
    model_b = Path(str(state.get("model_b_path") or model_a)).expanduser()
    return model_a, model_b


def _run_turn(
    runtime: LocalModelRuntime,
    *,
    prompt: str,
    history: list[RuntimeMessage],
    system_prompt_override: str,
) -> tuple[str, float, float]:
    chunks: list[str] = []
    marks = {"first": None}
    started = perf_counter()

    def on_delta(chunk: str) -> None:
        if chunk and marks["first"] is None:
            marks["first"] = perf_counter()
        chunks.append(chunk)

    assistant = runtime.stream_turn(
        prompt=prompt,
        history=history,
        on_delta=on_delta,
        system_prompt_override=system_prompt_override,
    ).assistant.strip()
    finished = perf_counter()
    first_token_seconds = (marks["first"] - started) if marks["first"] is not None else -1.0
    total_seconds = finished - started
    return assistant, first_token_seconds, total_seconds


def parse_args() -> argparse.Namespace:
    default_a, default_b = _state_model_paths()
    parser = argparse.ArgumentParser(description="Headless two-model Linux benchmark.")
    parser.add_argument("--model-a", type=Path, default=default_a, help="Planner model directory")
    parser.add_argument("--model-b", type=Path, default=default_b, help="Verifier model directory")
    parser.add_argument("--prompt", default=DEFAULT_PROMPT, help="Seed problem")
    parser.add_argument("--review-prompt", default=DEFAULT_REVIEW_PROMPT, help="Verifier follow-up prompt")
    parser.add_argument("--system-a", default=DEFAULT_SYSTEM_A, help="System prompt for model A")
    parser.add_argument("--system-b", default=DEFAULT_SYSTEM_B, help="System prompt for model B")
    parser.add_argument("--temperature", type=float, default=0.2)
    parser.add_argument("--max-new-tokens", type=int, default=160)
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    started_a = perf_counter()
    runtime_a = LocalModelRuntime(model_dir=args.model_a, tools_enabled=False)
    runtime_a.temperature = args.temperature
    runtime_a.max_new_tokens = args.max_new_tokens
    load_a_seconds = perf_counter() - started_a

    started_b = perf_counter()
    runtime_b = LocalModelRuntime(model_dir=args.model_b, tools_enabled=False)
    runtime_b.temperature = args.temperature
    runtime_b.max_new_tokens = args.max_new_tokens
    load_b_seconds = perf_counter() - started_b

    planner_reply, planner_first_token, planner_total = _run_turn(
        runtime_a,
        prompt=args.prompt,
        history=[],
        system_prompt_override=args.system_a,
    )
    verifier_reply, verifier_first_token, verifier_total = _run_turn(
        runtime_b,
        prompt=args.review_prompt,
        history=[
            RuntimeMessage(role="user", content=args.prompt),
            RuntimeMessage(role="assistant", content=planner_reply),
        ],
        system_prompt_override=args.system_b,
    )

    print(f"model_a={args.model_a.resolve()}")
    print(f"model_b={args.model_b.resolve()}")
    print(f"load_a_seconds={load_a_seconds:.2f}")
    print(f"load_b_seconds={load_b_seconds:.2f}")
    print(f"planner_first_token_seconds={planner_first_token:.2f}")
    print(f"planner_total_seconds={planner_total:.2f}")
    print(f"verifier_first_token_seconds={verifier_first_token:.2f}")
    print(f"verifier_total_seconds={verifier_total:.2f}")
    print("planner_start")
    print(planner_reply)
    print("planner_end")
    print("verifier_start")
    print(verifier_reply)
    print("verifier_end")


if __name__ == "__main__":
    main()
