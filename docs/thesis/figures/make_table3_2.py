"""Table 3-2: the story-generation example as Markdown, printed to stdout so it
can be pasted into the chapter. Reads the same run as the storybook figures.
Run from anywhere:  .venv/bin/python docs/thesis/figures/make_table3_2.py
"""

from __future__ import annotations

import figlib

DESCRIPTION_CHARS = 110


def _abridge(text: str, limit: int) -> str:
    """Cut at a word boundary so the table never shows a half word."""
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    cut = text.rfind(" ", 0, limit)
    return text[: cut if cut > 0 else limit - 1].rstrip() + "…"


def main() -> None:
    run = figlib.load_run(figlib.load_sources()["themepark_ghibli"])
    result = run["result"]
    print(f"故事主題（使用者提供）：{result['effective_context']}")
    print()
    print(f"故事大綱（第一步，英文，不出現在繪本中）：{result['narrative']}")
    print()
    print("| 頁 | 照片描述（節錄） | 生成的頁面文字 |")
    print("|---|---|---|")
    for page in result["pages"]:
        description = _abridge(page["vlm_description"], DESCRIPTION_CHARS)
        print(f"| {page['page']} | {description} | {page['page_text']} |")


if __name__ == "__main__":
    main()
