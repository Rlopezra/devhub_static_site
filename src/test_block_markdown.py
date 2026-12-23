import unittest

from block_markdown import BlockType, block_to_block_type, extract_title, markdown_to_blocks


class TestMarkdownToBlocks(unittest.TestCase):
    def test_markdown_to_blocks(self):
        md = """This is **bolded** paragraph

This is another paragraph with _italic_ text and `code` here
This is the same paragraph on a new line

- This is a list
- with items
"""
        blocks = markdown_to_blocks(md)
        self.assertEqual(
            blocks,
            [
                "This is **bolded** paragraph",
                "This is another paragraph with _italic_ text and `code` here\nThis is the same paragraph on a new line",
                "- This is a list\n- with items",
            ],
        )

    def test_markdown_to_blocks_heading_paragraph_list(self):
        md = (
            "# This is a heading\n\n"
            "This is a paragraph of text. It has some **bold** and _italic_ words inside of it.\n\n"
            "- This is the first list item in a list block\n"
            "- This is a list item\n"
            "- This is another list item"
        )
        self.assertEqual(
            markdown_to_blocks(md),
            [
                "# This is a heading",
                "This is a paragraph of text. It has some **bold** and _italic_ words inside of it.",
                "- This is the first list item in a list block\n- This is a list item\n- This is another list item",
            ],
        )

    def test_markdown_to_blocks_excessive_newlines(self):
        md = "\n\n# Heading\n\n\n\nParagraph\n\n\n"
        self.assertEqual(
            markdown_to_blocks(md),
            ["# Heading", "Paragraph"],
        )

    def test_markdown_to_blocks_empty_input(self):
        self.assertEqual(markdown_to_blocks("   \n\n  "), [])


class TestBlockToBlockType(unittest.TestCase):
    def test_heading(self):
        self.assertEqual(block_to_block_type("# Heading 1"), BlockType.HEADING)
        self.assertEqual(block_to_block_type("###### Heading 6"), BlockType.HEADING)
        self.assertEqual(block_to_block_type("####### Too many"), BlockType.PARAGRAPH)
        self.assertEqual(block_to_block_type("#No space"), BlockType.PARAGRAPH)

    def test_code(self):
        block = "```\nprint('hi')\n```"
        self.assertEqual(block_to_block_type(block), BlockType.CODE)
        self.assertEqual(block_to_block_type("```\nunclosed"), BlockType.PARAGRAPH)

    def test_quote(self):
        block = "> quote line 1\n>no space line 2"
        self.assertEqual(block_to_block_type(block), BlockType.QUOTE)
        mixed = "> quote line 1\nnot a quote"
        self.assertEqual(block_to_block_type(mixed), BlockType.PARAGRAPH)

    def test_unordered_list(self):
        block = "- item 1\n- item 2"
        self.assertEqual(block_to_block_type(block), BlockType.ULIST)
        invalid = "- item 1\n-no space"
        self.assertEqual(block_to_block_type(invalid), BlockType.PARAGRAPH)

    def test_ordered_list(self):
        block = "1. first\n2. second\n3. third"
        self.assertEqual(block_to_block_type(block), BlockType.OLIST)
        wrong_start = "2. first\n3. second"
        self.assertEqual(block_to_block_type(wrong_start), BlockType.PARAGRAPH)
        skipped = "1. first\n3. third"
        self.assertEqual(block_to_block_type(skipped), BlockType.PARAGRAPH)

    def test_paragraph(self):
        self.assertEqual(
            block_to_block_type("Just a normal paragraph."),
            BlockType.PARAGRAPH,
        )


if __name__ == "__main__":
    unittest.main()


class TestExtractTitle(unittest.TestCase):
    def test_extract_title_basic(self):
        self.assertEqual(extract_title("# Hello"), "Hello")

    def test_extract_title_with_whitespace_and_body(self):
        md = "## Subtitle\n\n   #   Tolkien Fan Club   \n\nBody text"
        self.assertEqual(extract_title(md), "Tolkien Fan Club")

    def test_extract_title_missing_raises(self):
        with self.assertRaises(ValueError):
            extract_title("## Only H2\n\nParagraph")
