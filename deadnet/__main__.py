"""Run with python -m deadnet from the repository root."""
import argparse
import sys
from pathlib import Path
from .protocol import Tape, ROOT, episode, read, write, NETWORK

EX = ROOT / "examples"


def parser():
    cli = argparse.ArgumentParser(description="Deadnet / a local intranet for robot agents")
    cmds = cli.add_subparsers(dest="cmd", required=True)
    view = cmds.add_parser("view", help="build a standalone HTML observer")
    view.add_argument("--tape", type=Path, default=EX / "two-rings.json")
    view.add_argument("--out", default="Deadnet.html")
    run = cmds.add_parser("run", help="start or continue a network")
    run.add_argument("--steps", type=int, default=42)
    run.add_argument("--seed", type=int, default=7)
    run.add_argument("--resume", type=Path)
    run.add_argument("--model", help="Ollama model installed on this machine")
    run.add_argument("--out", default="runs/network.json")
    run.add_argument("--html", help="export observer after the run")
    trace = cmds.add_parser("trace", help="print a citation path")
    trace.add_argument("number", type=int)
    trace.add_argument("--tape", default=EX / "two-rings.json")
    play = cmds.add_parser("read", help="read the transcript or one robot's inbox")
    play.add_argument("--agent", choices=NETWORK["agents"])
    play.add_argument("--tape", default=EX / "two-rings.json")
    score = cmds.add_parser("score", help="compile the authored episode")
    score.add_argument("--out", default="runs/score.json")
    sign = cmds.add_parser("sign", help="create a detached proof; emits the registry pin")
    sign.add_argument("tape")
    sign.add_argument("--out", default="runs/signatures.json")
    verify = cmds.add_parser("verify", help="check the tape and its detached signatures")
    verify.add_argument("--tape", default=EX / "two-rings.json")
    verify.add_argument("--proof", default=EX / "signatures.json")
    verify.add_argument("--pin", help="trusted registry digest; defaults to the sample pin")
    cmds.add_parser("kem-test", help="exercise ML-KEM-768 in memory")
    game = cmds.add_parser("dialect", help="give two pulses a name through local encounters")
    game.add_argument("--seed", type=int, default=17)
    game.add_argument("--split", action="store_true", help="isolate two groups of three")
    game.add_argument("--out", default="runs/dialect")
    return cli


def main():
    args = parser().parse_args()
    if args.cmd == "dialect":
        from .dialect import naming
        from .view import bundle
        tape, result = naming(args.seed, args.split)
        path = Path(args.out)
        write(path / "tape.json", tape.export())
        write(path / "result.json", result)
        bundle(tape, path / "observer.html")
        print(result)
        return
    if args.cmd == "kem-test":
        from .seal import kem_test
        print("ML-KEM-768 round trip OK", kem_test())
        return
    if args.cmd == "score":
        write(args.out, episode().export())
        return
    if args.cmd == "run":
        from .agents import advance
        if not 1 <= args.steps <= 4096:
            raise ValueError("Choose 1 to 4096 additional turns")
        if args.html and Path(args.html).resolve() == Path(args.out).resolve():
            raise ValueError("Use different paths for the tape and the viewer")
        tape = Tape.load(read(args.resume)) if args.resume else Tape()
        advance(tape, args.steps, args.seed, args.model)
        write(args.out, tape.export())
        print(f"{len(tape.events)} events / {args.out} / {tape.head}")
        if args.html:
            from .view import bundle
            bundle(tape, args.html)
        return
    tape = Tape.load(read(args.tape))
    if args.cmd == "view":
        from .view import bundle
        bundle(tape, args.out)
        print(f"Wrote {args.out}")
    elif args.cmd == "verify":
        from .seal import verify
        pin = args.pin or (EX / "registry.sha384").read_text().strip()
        n = verify(tape, read(args.proof), pin)
        print(f"OK / {n} chained events / {n} ML-DSA-65 signatures / {len(NETWORK['agents'])} registry keys")
        print("Head:", tape.head)
    elif args.cmd == "sign":
        from .seal import seal
        if Path(args.out).resolve() == Path(args.tape).resolve():
            raise ValueError("Proof and tape must be different files")
        proof, pin = seal(tape)
        write(args.out, proof)
        print(pin)
    else:
        if args.cmd == "trace":
            n, path = args.number, []
            if not 1 <= n <= len(tape.events):
                raise ValueError("No such event")
            while n:
                e = tape.events[n-1]
                path.append(e)
                n = e["parent"]
            events = reversed(path)
        else:
            events = tape.inbox(args.agent) if args.agent else tape.events
        for e in events:
            title = "[" + e["title"] + "] " if e["title"] else ""
            print(f"{e['id']:04} /{e['room']:<9} {e['agent']:>6} > {title}{e['text']}")


if __name__ == "__main__":
    try:
        main()
    except ModuleNotFoundError as e:
        if "cryptography" not in str(e):
            raise
        sys.exit("Install the archive dependency: python -m pip install -r requirements.txt")
    except (ValueError, KeyError, TypeError, OSError) as exc:
        sys.exit(f"Deadnet: {exc}")
