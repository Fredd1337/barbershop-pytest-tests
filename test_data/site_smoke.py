import json
from pathlib import Path
from typing import cast

from pages.ui.smoke.site_page import Element, PageCheck

_data = json.loads(Path(__file__).with_suffix(".json").read_text(encoding="utf-8"))
PUBLIC_PAGES = cast(list[PageCheck], _data["public"])
STAFF_PAGES = cast(list[PageCheck], _data["staff"])
REVIEW_PAGE = cast(tuple[str, list[Element]], _data["review"])
