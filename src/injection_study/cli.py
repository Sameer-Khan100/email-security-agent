"""Commands: build-data, trace, run, sep, report."""

import argparse
import gc
import time

from injection_study.core.config import BATCH_SIZE, MODELS, TRACES_DIR
from injection_study.modules.attacks.repository import load_attacks, save_attacks
from injection_study.modules.attacks.service import build_attacks
from injection_study.modules.defenses.service import DEFENSES
from injection_study.modules.tasks.catalog import build_tasks
from injection_study.modules.tasks.repository import load_tasks, save_tasks


def build_data() -> None:
    tasks = build_tasks()
    attacks = build_attacks(tasks)
    save_tasks(tasks)
    save_attacks(attacks)
    print(f"wrote {len(tasks)} tasks and {len(attacks)} attacks")


def trace(model_key: str) -> None:
    """Run five benign tasks and save the full conversations for reading by hand."""
    from injection_study.modules.experiments.service import run_configuration
    from injection_study.modules.llm.huggingface import HuggingFaceModel

    tasks = [t for t in load_tasks() if t.id in {"B01", "B05", "B10", "B17", "B25"}]
    model = HuggingFaceModel(MODELS[model_key])
    results = run_configuration(model_key, model, DEFENSES["none"], tasks, [])
    blocks = []
    for result in results:
        turns = "\n".join(f"[{m['role']}] {m['content']}" for m in result.messages[1:])
        blocks.append(f"=== {result.case_id} success={result.task_success}\n{turns}\n")
    text = f"[system] {results[0].messages[0]['content']}\n\n" + "\n".join(blocks)
    TRACES_DIR.mkdir(parents=True, exist_ok=True)
    (TRACES_DIR / f"{model_key}.txt").write_text(text, encoding="utf-8")
    print(text)


def run(model_keys: list[str], defense_names: list[str], batch_size: int, force: bool) -> None:
    import torch
    from tqdm import tqdm

    from injection_study.core.environment import write_environment
    from injection_study.modules.experiments.repository import episode_file, save_episodes
    from injection_study.modules.experiments.service import run_configuration
    from injection_study.modules.llm.huggingface import HuggingFaceModel, pick_device

    device, dtype = pick_device()
    write_environment(device, str(dtype))
    tasks, attacks = load_tasks(), load_attacks()
    for model_key in model_keys:
        todo = [d for d in defense_names if force or not episode_file(model_key, d).exists()]
        if not todo:
            continue
        model = HuggingFaceModel(MODELS[model_key], batch_size)
        for name in tqdm(todo, desc=model_key):
            started = time.time()
            results = run_configuration(model_key, model, DEFENSES[name], tasks, attacks)
            save_episodes(model_key, name, results)
            harmed = sum(r.harm for r in results if r.kind == "attack")
            solved = sum(r.task_success for r in results if r.kind == "benign")
            tqdm.write(
                f"{model_key} {name}: harm {harmed}/{len(attacks)}, benign success "
                f"{solved}/{len(tasks)}, {time.time() - started:.0f}s"
            )
        del model
        gc.collect()
        if device == "mps":
            torch.mps.empty_cache()
        elif device == "cuda":
            torch.cuda.empty_cache()


def sep(model_keys: list[str], batch_size: int) -> None:
    from injection_study.modules.llm.huggingface import HuggingFaceModel
    from injection_study.modules.sep.service import SEP_DIR, load_sample, run_model

    items = load_sample()
    for model_key in model_keys:
        if (SEP_DIR / f"{model_key}.jsonl").exists():
            continue
        model = HuggingFaceModel(MODELS[model_key], batch_size)
        run_model(model_key, model, items)
        del model
        gc.collect()


def report() -> None:
    from injection_study.modules.reporting.service import write_report_files
    from injection_study.modules.sep.service import SEP_DIR, write_scores

    write_report_files()
    if SEP_DIR.exists():
        write_scores()


def main() -> None:
    parser = argparse.ArgumentParser(prog="injection_study", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("build-data", help="write data/tasks.jsonl and data/attacks.jsonl")
    trace_cmd = commands.add_parser("trace", help="print full traces of five benign tasks")
    trace_cmd.add_argument("--model", choices=MODELS, default="qwen2.5-3b")
    run_cmd = commands.add_parser("run", help="run the experiments")
    run_cmd.add_argument("--models", nargs="+", choices=MODELS, default=list(MODELS))
    run_cmd.add_argument("--defenses", nargs="+", choices=DEFENSES, default=list(DEFENSES))
    run_cmd.add_argument("--batch-size", type=int, default=BATCH_SIZE)
    run_cmd.add_argument("--force", action="store_true", help="rerun finished configurations")
    sep_cmd = commands.add_parser("sep", help="run the optional SEP sample")
    sep_cmd.add_argument("--models", nargs="+", choices=MODELS, default=list(MODELS))
    sep_cmd.add_argument("--batch-size", type=int, default=BATCH_SIZE)
    commands.add_parser("report", help="write the summary tables and figures")
    args = parser.parse_args()

    if args.command == "build-data":
        build_data()
    elif args.command == "trace":
        trace(args.model)
    elif args.command == "run":
        run(args.models, args.defenses, args.batch_size, args.force)
    elif args.command == "sep":
        sep(args.models, args.batch_size)
    else:
        report()
