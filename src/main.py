import os
import shutil
import sys
from pathlib import Path

from block_markdown import extract_title, markdown_to_html_node
from textnode import TextNode, TextType


def copy_directory(src_dir: str, dst_dir: str) -> None:
    if os.path.exists(dst_dir):
        shutil.rmtree(dst_dir)
    os.mkdir(dst_dir)

    for entry in os.listdir(src_dir):
        src_path = os.path.join(src_dir, entry)
        dst_path = os.path.join(dst_dir, entry)

        if os.path.isfile(src_path):
            shutil.copy(src_path, dst_path)
            print(f"Copied file: {src_path} -> {dst_path}")
        else:
            copy_directory(src_path, dst_path)


def generate_page(
    from_path: str,
    template_path: str,
    dest_path: str,
    basepath: str = "/",
) -> None:
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")

    with open(from_path, "r", encoding="utf-8") as f:
        markdown = f.read()

    with open(template_path, "r", encoding="utf-8") as f:
        template = f.read()

    html_content = markdown_to_html_node(markdown).to_html()
    title = extract_title(markdown)

    normalized_basepath = basepath if basepath.endswith("/") else f"{basepath}/"
    full_html = (
        template.replace("{{ Title }}", title)
        .replace("{{ Content }}", html_content)
        .replace('href="/', f'href="{normalized_basepath}')
        .replace('src="/', f'src="{normalized_basepath}')
    )

    dest_dir = os.path.dirname(dest_path)
    if dest_dir:
        os.makedirs(dest_dir, exist_ok=True)

    with open(dest_path, "w", encoding="utf-8") as f:
        f.write(full_html)


def generate_pages_recursive(
    dir_path_content: str,
    template_path: str,
    dest_dir_path: str,
    basepath: str = "/",
) -> None:
    for entry in os.listdir(dir_path_content):
        src_path = os.path.join(dir_path_content, entry)
        dest_path = os.path.join(dest_dir_path, entry)

        if os.path.isfile(src_path):
            if Path(src_path).suffix == ".md":
                html_dest = str(Path(dest_path).with_suffix(".html"))
                generate_page(src_path, template_path, html_dest, basepath)
        else:
            generate_pages_recursive(src_path, template_path, dest_path, basepath)


def main():
    basepath = sys.argv[1] if len(sys.argv) > 1 else "/"

    copy_directory("static", "docs")
    generate_pages_recursive("content", "template.html", "docs", basepath)

    node = TextNode(
        "This is some anchor text",
        TextType.LINK,
        "https://www.boot.dev",
    )
    print(node)


if __name__ == "__main__":
    main()
