from __future__ import annotations

import re
import unittest
from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class Node:
    def __init__(self, tag: str, attrs: list[tuple[str, str | None]]):
        self.tag = tag
        self.attrs = dict(attrs)
        self.children: list[Node] = []
        self.text_parts: list[str] = []

    @property
    def classes(self) -> set[str]:
        return set((self.attrs.get("class") or "").split())

    @property
    def text(self) -> str:
        parts = list(self.text_parts)
        parts.extend(child.text for child in self.children)
        return " ".join(" ".join(parts).split())


class TreeParser(HTMLParser):
    VOID_TAGS = {
        "area",
        "base",
        "br",
        "col",
        "embed",
        "hr",
        "img",
        "input",
        "link",
        "meta",
        "param",
        "source",
        "track",
        "wbr",
    }

    def __init__(self):
        super().__init__()
        self.root = Node("document", [])
        self.stack = [self.root]

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]):
        node = Node(tag, attrs)
        self.stack[-1].children.append(node)
        if tag not in self.VOID_TAGS:
            self.stack.append(node)

    def handle_endtag(self, tag: str):
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                del self.stack[index:]
                return

    def handle_data(self, data: str):
        if data.strip():
            self.stack[-1].text_parts.append(data)


def walk(node: Node):
    yield node
    for child in node.children:
        yield from walk(child)


def first_with_class(root: Node, class_name: str) -> Node | None:
    return next((node for node in walk(root) if class_name in node.classes), None)


def descendants_with_class(root: Node, class_name: str) -> list[Node]:
    return [node for node in walk(root) if class_name in node.classes]


def parse_hex(color: str) -> tuple[int, int, int]:
    value = color.removeprefix("#")
    return tuple(int(value[index : index + 2], 16) for index in (0, 2, 4))


def relative_luminance(color: str) -> float:
    channels = []
    for channel in parse_hex(color):
        normalized = channel / 255
        channels.append(
            normalized / 12.92
            if normalized <= 0.04045
            else ((normalized + 0.055) / 1.055) ** 2.4
        )
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]


def contrast_ratio(first: str, second: str) -> float:
    lighter, darker = sorted(
        (relative_luminance(first), relative_luminance(second)), reverse=True
    )
    return (lighter + 0.05) / (darker + 0.05)


class SiteContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        parser = TreeParser()
        parser.feed((ROOT / "index.html").read_text(encoding="utf-8"))
        cls.root = parser.root
        cls.css = (ROOT / "styles.css").read_text(encoding="utf-8")

    def test_selected_work_finishes_in_complete_desktop_rows(self):
        """A seventh card would recreate the visibly orphaned final grid row."""
        grid = first_with_class(self.root, "project-grid")
        self.assertIsNotNone(grid)
        cards = [
            child
            for child in grid.children
            if child.tag == "article" and "project-card" in child.classes
        ]
        self.assertGreaterEqual(len(cards), 6)
        self.assertEqual(len(cards) % 3, 0)

    def test_enterprise_work_is_presented_beyond_the_game_grid(self):
        """Enterprise delivery must not interrupt the game-first project sequence."""
        grid = first_with_class(self.root, "project-grid")
        self.assertNotIn("Enterprise Data & AI Delivery", grid.text)

        beyond_games = first_with_class(self.root, "beyond-games")
        self.assertIsNotNone(beyond_games)
        self.assertIn("Enterprise Data & AI Delivery", beyond_games.text)

    def test_hero_shows_an_ordered_game_production_lifecycle(self):
        """Removing or reordering a lifecycle stage would weaken the studio-native cue."""
        lifecycle = first_with_class(self.root, "production-lifecycle")
        self.assertIsNotNone(lifecycle)
        positions = [
            lifecycle.text.index(label)
            for label in ("Active development", "Launch", "Post-launch", "Live ops")
        ]
        self.assertEqual(positions, sorted(positions))

    def test_repeated_value_summary_is_not_a_separate_section(self):
        """Restoring the value summary would recreate the redundant middle viewport."""
        self.assertIsNone(first_with_class(self.root, "value-section"))

    def test_blaugrana_palette_keeps_primary_text_contrast_accessible(self):
        """Brand-color edits must retain readable foreground/background contrast."""
        variables = dict(
            re.findall(r"--([\w-]+):\s*(#[0-9a-fA-F]{6})\s*;", self.css)
        )
        for name in (
            "blau",
            "blau-light",
            "blau-deep",
            "grana",
            "grana-bright",
            "ivory",
            "paper",
            "ink",
        ):
            self.assertIn(name, variables)

        self.assertGreaterEqual(
            contrast_ratio(variables["ivory"], variables["blau"]), 7
        )
        self.assertGreaterEqual(
            contrast_ratio(variables["paper"], variables["grana"]), 4.5
        )
        self.assertGreaterEqual(
            contrast_ratio(variables["grana-bright"], variables["blau"]), 4.5
        )
        self.assertGreaterEqual(
            contrast_ratio(variables["grana-bright"], variables["blau-light"]),
            4.5,
        )
        self.assertGreaterEqual(
            contrast_ratio(variables["paper"], variables["ink"]), 7
        )

    def test_paragraphs_do_not_contain_block_level_elements(self):
        """Invalid card markup can be rearranged unpredictably by browsers."""
        forbidden = {"article", "div", "hr", "ol", "section", "ul"}
        offenders = []
        for paragraph in (node for node in walk(self.root) if node.tag == "p"):
            nested_blocks = {
                node.tag for node in walk(paragraph) if node is not paragraph
            } & forbidden
            if nested_blocks:
                offenders.append(nested_blocks)
        self.assertEqual(offenders, [])


if __name__ == "__main__":
    unittest.main()
