"""Run phases 0..N. Configuration and rule derivation require the Run 1 review."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / 'src'))
from loris.pipeline import run

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--phase', type=int, choices=range(5), default=4,
                        help='Run prerequisites and phases 0 through N (default: 4).')
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--refresh', action='store_true', help='Rebuild source caches.')
    args = parser.parse_args()
    run(args.root.resolve(), args.phase, args.refresh)
