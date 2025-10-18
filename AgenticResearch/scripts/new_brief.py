#!/usr/bin/env python3
import sys, datetime, pathlib
base = pathlib.Path(__file__).resolve().parents[1]
tmpl = base / "prompts" / "Claude_Research_Summarizer.md"
if not tmpl.exists():
    print("Template not found:", tmpl)
    sys.exit(1)
title = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "untitled"
date = datetime.datetime.now().strftime("%Y-%m-%d_%H%M")
safe = "".join(c if c.isalnum() or c in "-_." else "_" for c in title)[:60]
out = base / "research" / f"{date}__{safe}.md"
content = tmpl.read_text(encoding="utf-8").replace("## SOURCE MATERIAL", f"# {title}\n\n## SOURCE MATERIAL")
out.write_text(content, encoding="utf-8")
print("Created", out)
