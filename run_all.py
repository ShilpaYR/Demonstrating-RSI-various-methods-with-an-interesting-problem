"""Run every codelab in course order, then the sealed final check and the payoff demo.

    python run_all.py            # everything (about 1-2 minutes on a laptop CPU)
    python run_all.py dream      # only the Dream-RSI group (also: aide2, scientist2)
"""
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STEPS = {
    "dream": ["labs/02_dream_rsi/step_07_discovery_tree/run.py",
              "labs/02_dream_rsi/step_08_replay/run.py",
              "labs/02_dream_rsi/step_09_online/run.py",
              "labs/02_dream_rsi/extension_dream_loop/run.py"],
    "aide2": ["labs/04_aide2/step_13_inner_research/run.py",
              "labs/04_aide2/step_14_outer_research/run.py",
              "labs/04_aide2/step_15_ignition/run.py",
              "labs/04_aide2/extension_outer_loop/run.py"],
    "scientist2": ["labs/06_scientist_two/step_18_hypothesis/run.py",
                   "labs/06_scientist_two/step_19_screen_ablate/run.py",
                   "labs/06_scientist_two/step_20_review_rebuttal/run.py",
                   "labs/06_scientist_two/step_21_successive_results/run.py"],
    "final": ["final_check.py", "apps/green_mix_designer.py"],
}


def main():
    groups = sys.argv[1:] or list(STEPS)
    t_all = time.perf_counter()
    for g in groups:
        for script in STEPS[g]:
            t0 = time.perf_counter()
            proc = subprocess.run([sys.executable, str(ROOT / script)], cwd=ROOT)
            status = "OK" if proc.returncode == 0 else f"FAILED (exit {proc.returncode})"
            print(f"\n>>> {script}: {status} in {time.perf_counter() - t0:.1f}s\n")
            if proc.returncode != 0:
                sys.exit(proc.returncode)
    print(f"All requested steps finished in {time.perf_counter() - t_all:.1f}s")


if __name__ == "__main__":
    main()
