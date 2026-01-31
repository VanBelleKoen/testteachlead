from enum import Enum
from textnode import text_to_textnodes, text_node_to_html_node


class BlockType(Enum):
    PARAGRAPH = "paragraph"
    HEADING = "heading"
    CODE = "code"
    QUOTE = "quote"
    UNORDERED_LIST = "unordered_list"
    ORDERED_LIST = "ordered_list"
    TABLE = "table"


def markdown_to_blocks(markdown):
    """
    Split a markdown document into blocks.
    Blocks are separated by double newlines, but code blocks are kept intact.
    Leading/trailing whitespace is stripped from each block.
    Empty blocks are removed.
    """
    lines = markdown.split("\n")
    blocks = []
    current_block = []
    in_code_block = False
    
    for line in lines:
        # Check if we're entering or exiting a code block
        if line.strip().startswith("```"):
            in_code_block = not in_code_block
            current_block.append(line)
        elif line.strip() == "" and not in_code_block:
            # Empty line outside code block - potential block separator
            if current_block:
                # Check if next line is also empty (double newline)
                blocks.append("\n".join(current_block))
                current_block = []
        else:
            # Regular line or line inside code block
            if not current_block and line.strip() == "":
                # Skip leading empty lines
                continue
            current_block.append(line)
    
    # Add the last block if it exists
    if current_block:
        blocks.append("\n".join(current_block))
    
    # Strip and filter empty blocks
    result = []
    for block in blocks:
        stripped = block.strip()
        if stripped:
            result.append(stripped)
    
    return result


def block_to_block_type(block):
    """
    Determine the type of a markdown block.
    Assumes leading/trailing whitespace has been stripped.
    """
    lines = block.split("\n")
    
    if block.startswith("#"):
        hash_count = 0
        for char in block:
            if char == "#":
                hash_count += 1
            else:
                break
        
        if 1 <= hash_count <= 6 and len(block) > hash_count and block[hash_count] == " ":
            return BlockType.HEADING
    
    if block.startswith("```") and block.endswith("```"):
        return BlockType.CODE
    
    if all(line.startswith(">") for line in lines):
        return BlockType.QUOTE
    
    # Check for table (must have at least 2 lines, with | delimiters)
    if len(lines) >= 2 and all("|" in line for line in lines):
        # Second line should be separator line with dashes
        separator = lines[1].strip()
        if all(c in "|-: " for c in separator) and "-" in separator:
            return BlockType.TABLE
    
    # Support both - and * for unordered lists (with optional leading whitespace)
    if all(line.strip().startswith("- ") or line.strip().startswith("* ") for line in lines if line.strip()):
        return BlockType.UNORDERED_LIST
    
    is_ordered = True
    for i, line in enumerate(lines):
        expected_num = i + 1
        expected_prefix = f"{expected_num}. "
        if not line.startswith(expected_prefix):
            is_ordered = False
            break
    
    if is_ordered and len(lines) > 0:
        return BlockType.ORDERED_LIST
    
    return BlockType.PARAGRAPH


def text_to_children(text):
    """
    Convert text with inline markdown to a list of HTMLNode children.
    """
    text_nodes = text_to_textnodes(text)
    children = []
    for text_node in text_nodes:
        html_node = text_node_to_html_node(text_node)
        children.append(html_node)
    return children


def _paragraph_to_html(block):
    """Convert a paragraph block to HTML."""
    from htmlnode import ParentNode
    normalized_text = block.replace("\n", " ")
    children = text_to_children(normalized_text)
    return ParentNode("p", children)


def _heading_to_html(block):
    """Convert a heading block to HTML."""
    from htmlnode import ParentNode
    level = 0
    for char in block:
        if char == "#":
            level += 1
        else:
            break
    heading_text = block[level + 1:]
    children = text_to_children(heading_text)
    return ParentNode(f"h{level}", children)


def _code_to_html(block):
    """Convert a code block to HTML with language-specific syntax highlighting."""
    from htmlnode import ParentNode, LeafNode
    # Extract language identifier from ```language
    first_line = block.split("\n")[0]
    language = first_line[3:].strip()  # Remove ``` and get language
    
    # Extract code content
    code_text = block[3:-3]
    if code_text.startswith("\n"):
        code_text = code_text[1:]
    
    # Remove language identifier from code text if it's on the first line
    if language and code_text.startswith(language):
        code_text = code_text[len(language):]
        if code_text.startswith("\n"):
            code_text = code_text[1:]
    
    # Add language class for syntax highlighting
    props = {"class": f"language-{language}"} if language else None
    code_node = LeafNode("code", code_text, props)
    return ParentNode("pre", [code_node])


def _quote_to_html(block):
    """Convert a quote block to HTML."""
    from htmlnode import ParentNode
    lines = block.split("\n")
    quote_lines = []
    for line in lines:
        if line.startswith("> "):
            quote_lines.append(line[2:])
        else:
            quote_lines.append(line[1:])
    quote_text = "\n".join(quote_lines)
    children = text_to_children(quote_text)
    return ParentNode("blockquote", children)


def _table_to_html(block):
    """Convert a table block to HTML."""
    from htmlnode import ParentNode, LeafNode
    lines = block.split("\n")
    
    # First line is header
    header_line = lines[0]
    # Second line is separator (skip it)
    # Remaining lines are body rows
    body_lines = lines[2:]
    
    def parse_row(line):
        """Parse a table row and return cell contents."""
        # Remove leading/trailing pipes and split
        cells = line.strip().strip("|").split("|")
        return [cell.strip() for cell in cells]
    
    # Parse header
    header_cells = parse_row(header_line)
    header_nodes = []
    for cell in header_cells:
        children = text_to_children(cell)
        header_nodes.append(ParentNode("th", children))
    thead = ParentNode("thead", [ParentNode("tr", header_nodes)])
    
    # Parse body rows
    body_rows = []
    for line in body_lines:
        if line.strip():  # Skip empty lines
            row_cells = parse_row(line)
            row_nodes = []
            for cell in row_cells:
                children = text_to_children(cell)
                row_nodes.append(ParentNode("td", children))
            body_rows.append(ParentNode("tr", row_nodes))
    
    tbody = ParentNode("tbody", body_rows)
    return ParentNode("table", [thead, tbody])


def _unordered_list_to_html(block):
    """Convert an unordered list block to HTML."""
    from htmlnode import ParentNode
    lines = block.split("\n")
    list_items = []
    for line in lines:
        # Strip leading whitespace and support both - and * prefixes
        stripped = line.strip()
        if stripped.startswith("- "):
            item_text = stripped[2:]
        elif stripped.startswith("* "):
            item_text = stripped[2:]
        else:
            item_text = stripped
        children = text_to_children(item_text)
        list_items.append(ParentNode("li", children))
    return ParentNode("ul", list_items)


def _ordered_list_to_html(block):
    """Convert an ordered list block to HTML."""
    from htmlnode import ParentNode
    lines = block.split("\n")
    list_items = []
    for i, line in enumerate(lines):
        prefix_length = len(f"{i + 1}. ")
        item_text = line[prefix_length:]
        children = text_to_children(item_text)
        list_items.append(ParentNode("li", children))
    return ParentNode("ol", list_items)


def markdown_to_html_node(markdown):
    """
    Convert a full markdown document to a single parent HTMLNode.
    Returns a div containing all the block-level elements.
    """
    from htmlnode import ParentNode
    
    blocks = markdown_to_blocks(markdown)
    block_nodes = []
    
    for block in blocks:
        block_type = block_to_block_type(block)
        
        match block_type:
            case BlockType.PARAGRAPH:
                block_nodes.append(_paragraph_to_html(block))
            case BlockType.HEADING:
                block_nodes.append(_heading_to_html(block))
            case BlockType.CODE:
                block_nodes.append(_code_to_html(block))
            case BlockType.QUOTE:
                block_nodes.append(_quote_to_html(block))
            case BlockType.TABLE:
                block_nodes.append(_table_to_html(block))
            case BlockType.UNORDERED_LIST:
                block_nodes.append(_unordered_list_to_html(block))
            case BlockType.ORDERED_LIST:
                block_nodes.append(_ordered_list_to_html(block))
    
    return ParentNode("div", block_nodes)
