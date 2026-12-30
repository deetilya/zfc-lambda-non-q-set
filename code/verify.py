"""Check the preserved source, concordance and finite examples with Python 3.10+.

Run python -B code/verify.py from the package root. No Lean invocation, network
access, third-party packages or file writes are needed.
"""

import hashlib
import re
import tarfile
import zipfile
from itertools import combinations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIGEST = "65b7a91e6375c9b82c149a00ec75aa9e51b7df587063f31200078290e6df6e23"
AXIOMS = "'OMA.solution' depends on axioms: [propext, Classical.choice, Quot.sound]"
BASE = ROOT / "arxiv" / "zfc-lambda-non-q-set-arxiv"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def declarations(source):
    """Read the namespace/section syntax used by this exact, hash-pinned file."""
    stack = []
    result = []
    # Keep lines of block comments as blank lines so positions remain physical.
    source = re.sub(r"/-.*?-/", lambda m: "\n" * m[0].count("\n"), source, flags=re.S)
    for number, text in enumerate(source.splitlines(), 1):
        text = text.split("--", 1)[0].rstrip()
        if text in ("section", "noncomputable section"):
            stack.append("")
        elif text.startswith("namespace "):
            stack.append(text.split()[1])
        elif text == "end" or text.startswith("end "):
            require(stack and stack.pop() == text[3:].strip(), f"Unexpected end on {number}")
        elif match := re.match(r"^(abbrev|def|structure|theorem) ([\w.]+)\b", text):
            name = ".".join(s for s in stack + [match[2]] if s)
            result.append((name, number))
    require(not stack, "Unclosed namespace or section")
    return result


def concordance(tex):
    tables = re.findall(r"\\begin\{tabular\*\}(.*?)\\end\{tabular\*\}", tex, re.S)
    require(len(tables) == 2, "Expected two concordance tables")
    rows = []
    for table in tables:
        count = 0
        for line in table.splitlines():
            if "&" not in line or line.startswith("Mathematical step &"):
                continue
            match = re.fullmatch(r"[^&]+& \\cl\{([^}]+)\} & ([0-9]+)\\\\", line)
            require(match, f"Unrecognized concordance row {line!r}")
            name = match[1].replace(r"\_", "_")
            if name != "OMA.solution":
                name = "LambdaExample." + name
            rows.append((name, int(match[2])))
            count += 1
        require(count == 43, f"Expected 43 data rows in each table, got {count}")
    return rows


def check_sources():
    proof = (ROOT / "lean/ZfcLambdaNonQSet.lean").read_bytes()
    require(sha(proof) == DIGEST, "Lean file digest changed")
    require(len(proof) == 33824 and proof.count(b"\n") == 852 and
            proof.endswith(b"\n") and b"\r" not in proof, "Lean size or line endings")
    source = proof.decode("utf-8")
    require(not re.search(r"\b(sorry|admit|axiom|native_decide)\b", source), "Unexpected token")
    require(source.startswith("import OMAStatements.S_mo_507641\n"), "Wrong import")
    require(source.endswith("theorem OMA.solution : type_of% @OMA.S_mo_507641.main := by\n"
                            "  exact LambdaExample.result\n"), "Wrong theorem binding")
    audit = (ROOT / "lean/lean_audit.log").read_text(encoding="ascii").splitlines()
    require(audit == ["leanprover/lean4:v4.33.1", AXIOMS, '"verdict": "accepted"'],
            "Unexpected verification excerpt")
    print("Lean source | 852 lines | 33,824 bytes | UTF-8, LF | SHA-256", DIGEST)
    print("Recorded toolchain and verdict |", audit[0], "|", audit[2])
    print(AXIOMS)
    print("The stored record was checked. Lean was not run.")

    data = (ROOT / "paper/manuscript.tex").read_bytes()
    tex = data.decode("ascii")
    require(DIGEST[:32] + "\\\\\n" + DIGEST[32:] in tex, "Wrong printed digest")
    declared, printed = declarations(source), concordance(tex)
    require(len(declared) == len(printed) == 86, "Incomplete declaration coverage")
    require(len(set(name for name, _ in declared)) == 86, "Duplicate declaration")
    for want, got in zip(declared, printed, strict=True):
        require(want == got, f"Concordance mismatch: Lean {want}, TeX {got}")
    print("Concordance | 86/86 exact namespace, declaration and physical start-line matches")
    for name, line in printed:
        print(f"{line:4d}  {name}")

    refs = set(re.findall(r"\\(?:eq)?ref\{([^}]+)\}", tex))
    labels = re.findall(r"\\label\{([^}]+)\}", tex)
    cited = {key.strip() for group in re.findall(r"\\cite(?:\[[^]]*\])?\{([^}]+)\}", tex)
             for key in group.split(",")}
    items = re.findall(r"\\bibitem\{([^}]+)\}", tex)
    require(len(labels) == len(set(labels)) and refs <= set(labels), "Label or reference error")
    require(len(items) == len(set(items)) == 9 and set(items) == cited, "Bibliography mismatch")
    require(not re.search(r"\\(?:input|include|bibliography|includegraphics)\s*\{", tex),
            "An external TeX input was introduced")
    print(f"TeX | ASCII | {len(labels)} distinct labels | {len(items)}/9 entries cited")
    print("TeX SHA-256", sha(data))
    return data


def check_tags():
    """All nonempty increasing subsequences of the integers from 0 to 11."""
    seqs = thresholds = bounds = 0
    for size in range(1, 13):
        for f in combinations(range(12), size):
            seqs += 1
            tags = [sum(value <= n for value in f) for n in range(12)]
            for i, value in enumerate(f):
                crossing = next(n for n, tag in enumerate(tags) if tag > i)
                require(crossing == value and tags[value] == i + 1, f"Crossing {f}, {i}")
                for n, tag in enumerate(tags):
                    require((tag > i) == (value <= n), f"Threshold {f}, {i}, {n}")
                    thresholds += 1
                for stop in range(value):
                    require(all(tag <= i for tag in tags[:stop + 1]), f"Tag bound {f}, {i}, {stop}")
                    bounds += 1
    require((seqs, thresholds, bounds) == (4095, 294912, 135168), "Tag coverage changed")
    print(f"Tags | {seqs:,} sequences | {thresholds:,} threshold triples | "
          f"{bounds:,} prefix bounds | first crossings and zero included")


def check_prefixes():
    """Binary allowed words, with 0 blank and 2 the first forbidden token.

    A stream has three arbitrary ternary entries and then only twos. Through
    the first forbidden token, four positions therefore determine every test.
    For longer binary words put h(s) = len(s). They add no agreement sets,
    since the fourth entry is 2. The bound at a length above 3 is that length.
    """
    words = [s for r in range(4) for s in product((0, 1), repeat=r)]
    streams = [s + (2,) for s in product(range(3), repeat=3)]
    assignments = cases = outside = base_equal = step_equal = 0
    for lengths in product(*(range(len(s), 4) for s in words)):
        assignments += 1
        h = dict(zip(words, lengths, strict=True))
        exact = [max(h[s] for s in words if len(s) == r) for r in range(4)]
        upto = [max(exact[:r + 1]) for r in range(4)]
        # The proof takes words of exactly r letters. The alternative uses
        # all lengths <= r and allows one extra coordinate in the recursion.
        q, q_plus = [exact[0]], [upto[0]]
        for _ in range(3):
            r, u = q[-1], q_plus[-1] + 1
            q.append(exact[r] if r <= 3 else r)
            q_plus.append(upto[u] if u <= 3 else u)
        for x in streams:
            inside = any(x[:h[s]] == s + (0,) * (h[s] - len(s)) for s in words)
            positions = [p for p, token in enumerate(x) if token != 0]
            last = positions.index(x.index(2))
            for n in range(last + 1):
                cases += 1
                t = positions[n]
                if not inside:
                    outside += 1
                    require(t < q[n] and t < q_plus[n], f"Bound failed for {x}, {n}, {h}")
                # Count each equality once, at the index of the tested token.
                prefix = () if n == 0 else x[:positions[n - 1] + 1]
                if t == h[prefix]:
                    require(inside, f"Cutoff equality failed for {x}, {n}, {h}")
                    if n == 0:
                        base_equal += 1
                    else:
                        step_equal += 1
    require((assignments, cases, outside, base_equal, step_equal) ==
            (576, 26496, 6984, 3888, 5760), "Prefix coverage changed")
    print(f"Prefixes | {assignments} assignments x {len(streams)} streams | {cases:,} eligible cases")
    print(f"Outside the agreement set | {outside:,} strict bounds passed for both recursions")
    print(f"Cutoff equality forces membership | {base_equal:,} base | {step_equal:,} successor")


def check_archives(tex):
    for suffix in (".tar.gz", ".zip"):
        path = BASE.with_suffix(suffix)
        if suffix == ".zip":
            with zipfile.ZipFile(path) as archive:
                require(archive.namelist() == ["manuscript.tex"], "Unexpected ZIP contents")
                require(archive.testzip() is None, "Damaged ZIP")
                payload = archive.read("manuscript.tex")
        else:
            with tarfile.open(path, mode="r:gz") as archive:
                members = archive.getmembers()
                require(len(members) == 1 and members[0].name == "manuscript.tex" and
                        members[0].isfile(), "Unexpected tar contents")
                with archive.extractfile(members[0]) as stream:
                    payload = stream.read()
        require(payload == tex, f"Source mismatch in {path.name}")
        print(f"{path.name} | identical manuscript.tex | SHA-256 {sha(path.read_bytes())}")


if __name__ == "__main__":
    manuscript = check_sources()
    check_tags()
    check_prefixes()
    check_archives(manuscript)
    print("PASS | Source, concordance, finite implications and archive contents")
