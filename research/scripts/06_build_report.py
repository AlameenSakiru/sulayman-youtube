"""Assemble REPORT.md from the hand-written parts and the generated table fragments."""
import os
import re

HERE = os.path.dirname(__file__)
P = os.path.join(HERE, "..", "parts")
ORDER = ["summary.md", "step1.md", "step2.md", "step3.md", "step4.md", "step5.md", "step6.md", "step7.md",
         "step8_rules.md", "step8_lanes.md", "step9_options.md", "deeper.md", "step9_pick.md", "round3.md", "round4.md", "round5.md", "limits.md", "files.md"]


def main():
    out = []
    for name in ORDER:
        txt = open(os.path.join(P, name)).read().strip()
        txt = re.sub(r"\{\{gen:([\w.]+)\}\}", lambda m: open(os.path.join(P, "gen", m.group(1))).read().strip(), txt)
        cad = os.path.join(P, "gen", "cadence.md")
        txt = txt.replace("{{cadence}}", open(cad).read().strip() if os.path.exists(cad) else "")
        out.append(txt)
    left = re.findall(r"\{\{[^}]+\}\}", "\n".join(out))
    if left:
        raise SystemExit(f"unfilled placeholders: {left}")
    open(os.path.join(HERE, "..", "REPORT.md"), "w").write("\n\n".join(out) + "\n")
    print("REPORT.md written,", sum(len(x) for x in out), "characters")


if __name__ == "__main__":
    main()
