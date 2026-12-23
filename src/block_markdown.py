from enum import Enum

from htmlnode import HTMLNode, ParentNode
from inline_markdown import text_to_textnodes
from textnode import TextNode, TextType, text_node_to_html_node


class BlockType(Enum):
    PARAGRAPH = "paragraph"
    HEADING = "heading"
    CODE = "code"
    QUOTE = "quote"
    ULIST = "unordered_list"
    OLIST = "ordered_list"


def markdown_to_blocks(markdown: str) -> list[str]:
    raw_blocks = markdown.split("\n\n")
    blocks: list[str] = []

    for block in raw_blocks:
        stripped = block.strip()
        if stripped:
            blocks.append(stripped)

    return blocks


def block_to_block_type(block: str) -> BlockType:
    lines = block.split("\n")

    if block.startswith(("# ", "## ", "### ", "#### ", "##### ", "###### ")):
        return BlockType.HEADING

    if len(lines) > 1 and lines[0].startswith("```") and lines[-1].startswith("```"):
        return BlockType.CODE

    if all(line.startswith(">") for line in lines):
        return BlockType.QUOTE

    if all(line.startswith("- ") for line in lines):
        return BlockType.ULIST

    if all(line.startswith(f"{i + 1}. ") for i, line in enumerate(lines)):
        return BlockType.OLIST

    return BlockType.PARAGRAPH


def extract_title(markdown: str) -> str:
    for line in markdown.splitlines():
        stripped = line.strip()
        if stripped.startswith("# "):
            return stripped[2:].strip()
    raise ValueError("No h1 header found in markdown")


def text_to_children(text: str) -> list[HTMLNode]:
    text_nodes = text_to_textnodes(text)
    return [text_node_to_html_node(node) for node in text_nodes]


def paragraph_to_html_node(block: str) -> ParentNode:
    normalized = " ".join(line.strip() for line in block.split("\n"))
    return ParentNode("p", text_to_children(normalized))


def heading_to_html_node(block: str) -> ParentNode:
    level = 0
    while level < len(block) and block[level] == "#":
        level += 1
    text = block[level + 1 :]
    return ParentNode(f"h{level}", text_to_children(text))


def code_to_html_node(block: str) -> ParentNode:
    lines = block.split("\n")
    code_text = "\n".join(lines[1:-1]) + "\n"
    code_node = text_node_to_html_node(TextNode(code_text, TextType.TEXT))
    return ParentNode("pre", [ParentNode("code", [code_node])])


def quote_to_html_node(block: str) -> ParentNode:
    lines = block.split("\n")
    cleaned_lines = []
    for line in lines:
        stripped = line[1:]
        if stripped.startswith(" "):
            stripped = stripped[1:]
        cleaned_lines.append(stripped)
    return ParentNode("blockquote", text_to_children("\n".join(cleaned_lines)))


def ulist_to_html_node(block: str) -> ParentNode:
    items = [line[2:] for line in block.split("\n")]
    li_nodes = [ParentNode("li", text_to_children(item)) for item in items]
    return ParentNode("ul", li_nodes)


def olist_to_html_node(block: str) -> ParentNode:
    items = [line.split(". ", 1)[1] for line in block.split("\n")]
    li_nodes = [ParentNode("li", text_to_children(item)) for item in items]
    return ParentNode("ol", li_nodes)


def markdown_to_html_node(markdown: str) -> ParentNode:
    blocks = markdown_to_blocks(markdown)
    children: list[HTMLNode] = []

    for block in blocks:
        block_type = block_to_block_type(block)
        if block_type == BlockType.PARAGRAPH:
            children.append(paragraph_to_html_node(block))
        elif block_type == BlockType.HEADING:
            children.append(heading_to_html_node(block))
        elif block_type == BlockType.CODE:
            children.append(code_to_html_node(block))
        elif block_type == BlockType.QUOTE:
            children.append(quote_to_html_node(block))
        elif block_type == BlockType.ULIST:
            children.append(ulist_to_html_node(block))
        elif block_type == BlockType.OLIST:
            children.append(olist_to_html_node(block))

    return ParentNode("div", children)
