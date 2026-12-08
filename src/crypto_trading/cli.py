"""CLI for paper-only demo (v137)."""
import argparse
from .strategies import generate_signals
from .security import redact_secrets, validate_input
from .data import generate_synthetic

def main():
    parser = argparse.ArgumentParser(description="Paper-only crypto trading info system demo (v137)")
    parser.add_argument("command", choices=["demo"], help="Command to run")
    parser.add_argument("--asset-class", default="major", help="Asset class: major, high_vol, stable, perp, defi, meme, etc.")
    args = parser.parse_args()

    if args.command == "demo":
        df = generate_synthetic()
        if not validate_input(df):
            print("Invalid input data")
            return
        signals = generate_signals(df, asset_class=args.asset_class)
        print(redact_secrets(str(signals)))

if __name__ == "__main__":
    main()
