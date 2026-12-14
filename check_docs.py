"""문서의 상대 링크와 Bash 예제 문법만 검사합니다. 명령은 실행하지 않습니다."""
from pathlib import Path
import re
import subprocess

root = Path(__file__).resolve().parent
links = commands = 0
for name in ("README.md", "CHECKLIST.md"):
    text = (root / name).read_text(encoding="utf-8")
    if text.count("```") % 2:
        raise SystemExit(f"{name}의 코드 블록이 닫히지 않았습니다.")
    for target in re.findall(r"\]\(([^)]+)\)", text):
        if target.startswith(("https://", "http://", "#")):
            continue
        if not (root / target.split("#")[0]).is_file():
            raise SystemExit(f"{name} 링크 오류 {target}")
        links += 1
    for block in re.findall(r"^```bash\n(.*?)^```", text, re.M | re.S):
        subprocess.run(["bash", "--noprofile", "--norc", "-n"], input=block, text=True, check=True)
        commands += len(block.strip().splitlines())
if not commands or not links:
    raise SystemExit("점검할 명령 또는 링크가 없습니다.")
print(f"상대 링크 {links}개 · 셸 예제 {commands}줄 문법 확인")
