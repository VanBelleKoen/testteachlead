# TestTeachLead - Personal Website & Blog

A Python-based static site generator powering my personal website and blog about software testing, test automation, and quality engineering. Built from scratch with custom Markdown parsing and a dark engineering-friendly theme.

## 🌐 Live Site

The site is deployed at: [https://testteachlead.be](https://testteachlead.be)

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Project Structure](#project-structure)
- [How It Works](#how-it-works)
- [Core Components](#core-components)
- [Installation & Setup](#installation--setup)
- [Usage](#usage)
- [Content Management](#content-management)
- [Build & Deployment](#build--deployment)
- [Custom Domain Configuration](#custom-domain-configuration)
- [Development](#development)
- [Technical Details](#technical-details)

## Overview

This is a custom static site generator built specifically for TestTeachLead, featuring:

- **41 blog posts** about test automation, Cypress, API testing, and software quality
- **18 project showcases** highlighting professional work
- **Custom Markdown parser** with robust error handling
- **Dark engineering-friendly theme** with cyan accents
- **Sticky navigation** with Home, Blogs, Projects, and Contact pages
- **Automated blog/project listing generation** sorted by date
- **GitHub Pages deployment** with custom domain

## Features

### Content Management
- Markdown to HTML conversion with support for all common syntax
- Automatic h1 header extraction from content
- Blog posts automatically sorted by publication date
- Project listings auto-generated from markdown files
- Frontmatter removal for clean content

### Parsing Capabilities
- **Code blocks** with proper preservation of blank lines
- **Lists** supporting both `*` and `-` markers
- **Inline formatting**: bold, italic, code, links, images
- **Blockquotes** with proper styling
- **Graceful error handling** for unbalanced delimiters

### Design
- **Dark slate background** (#1e2837) for reduced eye strain
- **Vibrant cyan accents** (#00d4ff) for links and highlights
- **Modern sans-serif fonts** (system font stack)
- **Sticky navigation header** that stays visible while scrolling
- **Responsive layout** centered at 900px max-width
- **Professional code block styling** with GitHub-inspired colors

## Project Structure

```
static_site_generator/
├── src/                      # Source code
│   ├── main.py              # Main orchestration & page generation
│   ├── htmlnode.py          # HTML node classes (HTMLNode, LeafNode, ParentNode)
│   ├── textnode.py          # Inline markdown parsing (TextNode, TextType)
│   ├── blockhandler.py      # Block-level markdown parsing (BlockType)
│   ├── test_htmlnode.py     # Tests for HTML nodes
│   ├── test_textnode.py     # Tests for text nodes
│   ├── test_blockhandler.py # Tests for block handlers
│   └── test_main.py         # Tests for main functions
├── content/                  # Markdown content files
│   ├── index.md             # Homepage content
│   ├── blog.md              # Auto-generated blog listing
│   ├── projects.md          # Auto-generated project listing
│   ├── contact/             # Contact page
│   │   └── index.md
│   ├── blog/                # 41 blog posts about testing
│   │   ├── Safetest.md
│   │   ├── Cypress*.md
│   │   └── ...
│   └── projects/            # 18 project showcases
│       ├── Argenta.md
│       ├── TestDataGenerator.md
│       └── ...
├── static/                   # Static assets
│   ├── index.css            # Dark theme styling
│   └── images/              # Image assets
├── docs/                     # Generated HTML output (served by GitHub Pages)
│   ├── index.html
│   ├── blog.html
│   ├── projects.html
│   ├── blog/                # Generated blog posts
│   ├── projects/            # Generated project pages
│   ├── contact/
│   ├── index.css            # Copied from static/
│   ├── images/              # Copied from static/
│   └── CNAME                # Custom domain configuration
├── template.html            # Base HTML template with navigation
├── extract_blogs.py         # Generate blog listing with dates
├── extract_projects.py      # Generate project listing
├── remove_frontmatter.py    # Remove YAML frontmatter from blogs
├── remove_frontmatter_projects.py  # Remove YAML frontmatter from projects
├── main.sh                  # Build and serve script
├── build.sh                 # Build only script
└── test.sh                  # Run all tests
```

## How It Works

### High-Level Flow

1. **Static Asset Copying**: All files from `static/` are recursively copied to `docs/`
2. **Markdown Processing**: All `.md` files in `content/` are discovered recursively
3. **HTML Generation**: Each markdown file is converted to HTML using the custom parser
4. **Template Application**: The HTML content is injected into the template with title extraction
5. **Site Serving**: The `docs/` directory is served via Python's HTTP server for local development

### Detailed Processing Pipeline

```
Markdown File (content/blog/post.md)
    ↓
1. Read markdown content
    ↓
2. Split into blocks (markdown_to_blocks) - handles code blocks properly
    ↓
3. Identify block types (heading, paragraph, list, code, quote)
    ↓
4. For each block:
    a. Parse inline markdown (bold, italic, code, links, images)
    b. Create TextNode objects
    c. Convert TextNodes to HTMLNode objects
    d. Build block-specific HTML structure
    ↓
5. Combine all blocks into single HTMLNode tree
    ↓
6. Convert HTMLNode tree to HTML string
    ↓
7. Extract h1 title from markdown
    ↓
8. Inject HTML and title into template.html
    ↓
9. Write to docs/blog/post.html
```

## Core Components

### 1. HTML Node System (`htmlnode.py`)

The foundation for building HTML structures programmatically.

**Classes:**
- `HTMLNode`: Base class for all HTML nodes
  - Properties: `tag`, `value`, `children`, `props`
  - Methods: `props_to_html()`, `__repr__()`

- `LeafNode(HTMLNode)`: Represents HTML elements with no children (text, images, links)
  - Examples: `<p>text</p>`, `<a href="...">link</a>`, `<img src="..." />`
  - Method: `to_html()` - renders the element as HTML string

- `ParentNode(HTMLNode)`: Represents HTML elements with children (divs, lists, etc.)
  - Examples: `<div>...</div>`, `<ul><li>...</li></ul>`
  - Method: `to_html()` - recursively renders children

**Example:**
```python
node = ParentNode("div", [
    LeafNode("p", "Hello"),
    LeafNode("a", "Click me", {"href": "/page"})
])
html = node.to_html()
# Output: <div><p>Hello</p><a href="/page">Click me</a></div>
```

### 2. Text Node System (`textnode.py`)

Handles inline markdown parsing (within a single line or paragraph).

**Key Components:**
- `TextType` enum: TEXT, BOLD, ITALIC, CODE, LINK, IMAGE
- `TextNode` class: Represents a chunk of text with a specific type
  - Properties: `text`, `text_type`, `url` (for links/images)

**Functions:**
- `split_nodes_delimiter()`: Splits text on delimiters like `**`, `*`, `` ` ``
- `extract_markdown_images()`: Finds image syntax `![alt](url)` using regex
- `extract_markdown_links()`: Finds link syntax `[text](url)` using regex
- `split_nodes_image()`: Splits TextNodes on image markers
- `split_nodes_link()`: Splits TextNodes on link markers
- `text_to_textnodes()`: Main function that processes all inline markdown in sequence
- `text_node_to_html_node()`: Converts TextNode to HTMLNode (LeafNode)

**Processing Order:**
1. Bold text (`**text**`)
2. Italic text (`*text*`)
3. Code (`\`code\``)
4. Images (`![alt](url)`)
5. Links (`[text](url)`)

### 3. Block Handler System (`blockhandler.py`)

Handles block-level markdown parsing (paragraphs, headings, lists, code blocks, etc.).

**Key Components:**
- `BlockType` enum: PARAGRAPH, HEADING, CODE, QUOTE, UNORDERED_LIST, ORDERED_LIST

**Functions:**
- `markdown_to_blocks()`: Splits markdown into blocks while tracking code block state (important: doesn't split on blank lines inside code blocks)
- `block_to_block_type()`: Identifies what type each block is (supports both `*` and `-` for lists)
- `text_to_children()`: Converts inline markdown to list of HTMLNodes
- `markdown_to_html_node()`: Main converter using match/case for block types

**Block Handlers:**
- `_paragraph_to_html()`: Wraps inline content in `<p>` tag
- `_heading_to_html()`: Creates `<h1>` through `<h6>` based on `#` count
- `_code_to_html()`: Wraps code in `<pre><code>` tags (preserves code block content)
- `_quote_to_html()`: Creates `<blockquote>` from lines starting with `>`
- `_unordered_list_to_html()`: Creates `<ul><li>` from lines starting with `*` or `-`
- `_ordered_list_to_html()`: Creates `<ol><li>` from numbered lines `1. 2. 3.`

**Parser Improvements:**
- Code block detection tracks state to prevent splitting on blank lines inside ```code blocks```
- Graceful handling of unbalanced delimiters (treats as plain text instead of crashing)
- Support for both `*` and `-` list markers

### 4. Main Generator (`main.py`)

Orchestrates the entire site generation process.

**Functions:**

- `extract_title(markdown)`: 
  - Extracts the first h1 header (`# Title`) from markdown
  - Raises exception if no h1 found
  - Returns the title text without the `#`

- `generate_page(from_path, template_path, dest_path)`:
  - Reads markdown file
  - Converts markdown to HTML using `markdown_to_html_node()`
  - Extracts title using `extract_title()`
  - Reads template file
  - Replaces `{{ Title }}` and `{{ Content }}` placeholders
  - Creates destination directory if needed
  - Writes final HTML file

- `generate_pages_recursive(dir_path_content, template_path, dest_dir_path)`:
  - Lists all entries in content directory
  - For each markdown file: calls `generate_page()`
  - For each subdirectory: creates corresponding directory in dest and recurses
  - Maintains exact directory structure from content to docs

- `copy_static_to_public(src_dir, dest_dir)`:
  - Deletes existing destination directory
  - Recreates empty destination directory
  - Calls `_copy_directory_contents()` to recursively copy all files

- `_copy_directory_contents(src, dest)`:
  - Lists all items in source directory
  - For files: copies using `shutil.copy()`
  - For directories: creates directory and recurses

- `main()`:
  - Sets up directory paths
  - Copies static assets
  - Generates all pages recursively

## Installation & Setup

### Prerequisites
- Python 3.10+ (requires match/case syntax)
- Git

### Clone Repository
```bash
git clone https://github.com/VanBelleKoen/static_site_generator.git
cd static_site_generator
```

### No Dependencies Required
This project uses only Python standard library modules:
- `os` - file and directory operations
- `shutil` - file copying
- `re` - regular expressions
- `enum` - enumerations
- `unittest` - testing

## Usage

### Local Development

Generate and serve the site locally:
```bash
sh main.sh
```
Then visit: `http://localhost:8888`

This script:
1. Runs `python3 src/main.py` to generate the site
2. Starts a Python HTTP server on port 8888 serving the `docs/` directory

### Build Only

To generate the site without serving:
```bash
sh build.sh
```

### Run Tests

Run all tests:
```bash
sh test.sh
```

Or run specific test files:
```bash
python3 -m unittest src/test_htmlnode.py
python3 -m unittest src/test_textnode.py
python3 -m unittest src/test_blockhandler.py
python3 -m unittest src/test_main.py
```

## Content Management

### Adding a New Blog Post

1. Create a markdown file in `content/blog/`:
```bash
touch content/blog/my-new-post.md
```

2. Add content with an h1 header:
```markdown
# My New Blog Post

Content goes here...
```

3. Regenerate blog listing:
```bash
python3 extract_blogs.py
```

4. Rebuild the site:
```bash
sh build.sh
```

### Adding a New Project

1. Create a markdown file in `content/projects/`:
```bash
touch content/projects/my-project.md
```

2. Add content with an h1 header:
```markdown
# My Project

Project description...
```

3. Regenerate project listing:
```bash
python3 extract_projects.py
```

4. Rebuild the site:
```bash
sh build.sh
```

### Content Helper Scripts

- `extract_blogs.py`: Generates [blog.md](content/blog.md) with all blog posts sorted by pubDate (newest first)
- `extract_projects.py`: Generates [projects.md](content/projects.md) with all project pages
- `remove_frontmatter.py`: Removes YAML frontmatter from blog files
- `remove_frontmatter_projects.py`: Removes YAML frontmatter from project files

## Build & Deployment

### Deploy to GitHub Pages

1. Commit and push changes:
```bash
git add .
git commit -m "Update site content"
git push
```

2. GitHub Pages automatically serves from the `docs/` directory

## Custom Domain Configuration

The site is configured for the custom domain **testteachlead.be**.

### 1. CNAME File

The CNAME file is located at `docs/CNAME`:
```
testteachlead.be
```

### 2. DNS Configuration

At your domain registrar, add these DNS records:

**A Records (for apex domain):**
```
Type: A    Name: @    Value: 185.199.108.153
Type: A    Name: @    Value: 185.199.109.153
Type: A    Name: @    Value: 185.199.110.153
Type: A    Name: @    Value: 185.199.111.153
```

**CNAME Record (for www subdomain - optional):**
```
Type: CNAME    Name: www    Value: VanBelleKoen.github.io
```

### 3. GitHub Pages Settings

1. Go to repository Settings → Pages
2. Under "Custom domain", enter: `testteachlead.be`
3. Wait for DNS check to pass (can take up to 48 hours)
4. Enable "Enforce HTTPS" once DNS is verified
4. Enable "Enforce HTTPS"

### 4. Update Build Script for Custom Domain

When using a custom domain, update `build.sh` to use `/` basepath:
```bash
#!/bin/bash
python3 src/main.py "/"
```

## Development

### Adding New Content

1. Create a new markdown file in `content/`:
```bash
mkdir -p content/blog/new-post
nano content/blog/new-post/index.md
```

2. Add markdown content with required h1 header:
4. Enable "Enforce HTTPS" once DNS is verified

## Development

### Testing Workflow

1. Make changes to source files in `src/`
2. Run tests to verify:
```bash
sh test.sh
```
3. Generate the site:
```bash
python3 src/main.py
```
4. View locally:
```bash
sh main.sh
```

### Site Structure

The site uses a sticky navigation header with:
- **Home** - Landing page
- **Blogs** - Listing of 41 blog posts about testing, automation, Cypress, etc.
- **Projects** - Listing of 18 professional projects
- **Contact** - Professional contact information (vanbelle.koen@gmail.com)

### Styling

The site features a dark, engineer-friendly theme defined in [static/index.css](static/index.css):
- Background: `#1e2837` (dark blue-gray)
- Primary text: `#e0e0e0` (light gray)
- Accent color: `#00d4ff` (cyan)
- Code blocks: `#2d3748` background
- System font stack for professional appearance

### Template Structure

The [template.html](template.html) includes:
- Sticky navigation header with links to all sections
- Responsive design
- Content injection via `{{ Title }}` and `{{ Content }}` placeholders

## Technical Details

### Markdown Support

**Inline Elements:**
- Bold: `**text**` → `<b>text</b>`
- Italic: `*text*` → `<i>text</i>`
- Code: `` `code` `` → `<code>code</code>`
- Links: `[text](url)` → `<a href="url">text</a>`
- Images: `![alt](url)` → `<img src="url" alt="alt" />`

**Block Elements:**
- Headings: `# H1` through `###### H6` → `<h1>` through `<h6>`
- Paragraphs: Plain text → `<p>text</p>`
- Code blocks: ` ```code``` ` → `<pre><code>...</code></pre>`
- Quotes: `> text` → `<blockquote>text</blockquote>`
- Unordered lists: `* item` or `- item` → `<ul><li>item</li></ul>`
- Ordered lists: `1. item` → `<ol><li>item</li></ol>`

### Parser Features

**Code Block Handling:**
The parser correctly handles code blocks by tracking state and not splitting on blank lines inside ` ``` ` fenced blocks.

**Delimiter Handling:**
Unbalanced delimiters (e.g., single `*` without closing) are treated as plain text rather than causing errors.

**List Support:**
Both `*` and `-` are supported for unordered lists.

```python
# Creating the tree
parent = ParentNode("div", [
    ParentNode("ul", [
        LeafNode("li", "Item 1"),
        LeafNode("li", "Item 2")
    ])
])

# Rendering (recursive)
parent.to_html()
# → calls children[0].to_html() (the ul)
#   → calls children[0].to_html() (first li)
#     → returns "<li>Item 1</li>"
#   → calls children[1].to_html() (second li)
#     → returns "<li>Item 2</li>"
#   → returns "<ul><li>Item 1</li><li>Item 2</li></ul>"
# → returns "<div><ul><li>Item 1</li><li>Item 2</li></ul></div>"
```

### Test Coverage

The project includes comprehensive test coverage:

- **HTMLNode Tests** (20 tests): Node creation, HTML rendering, prop handling
- **TextNode Tests** (54 tests): Inline markdown parsing, delimiter splitting, regex extraction

### Test Suite

The project includes comprehensive unit tests:

- `test_htmlnode.py`: Tests for HTML node creation and rendering
- `test_textnode.py`: Tests for inline markdown parsing
- `test_blockhandler.py`: Tests for block-level markdown parsing
- `test_main.py`: Tests for title extraction and page generation

Run all tests:
```bash
sh test.sh
```

### Limitations & Considerations

- **No hot reloading** - requires manual rebuild after changes
- **Full rebuild only** - no incremental building (all files regenerated)
- **Basic markdown** - supports core markdown features, no extended syntax
- **No syntax highlighting** - code blocks are styled but not syntax-highlighted
- **No search** - static site with no search functionality

## License

This project is available for personal and commercial use.

## Author

**Koen Van Belle**
- Website: [testteachlead.be](https://testteachlead.be)
- Email: vanbelle.koen@gmail.com
- Specializes in: Test automation, QA engineering, technical training

## Acknowledgments

Built with Python and passion for clean, simple static site generation.
