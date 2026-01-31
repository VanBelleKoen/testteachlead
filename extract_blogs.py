import os
import re

blog_dir = "content/blog"
blogs = []

for filename in os.listdir(blog_dir):
    if filename.endswith(".md"):
        filepath = os.path.join(blog_dir, filename)
        # Get file creation time (birthtime on macOS)
        stat_info = os.stat(filepath)
        # Use st_birthtime for creation time on macOS, fallback to st_ctime
        ctime = getattr(stat_info, 'st_birthtime', stat_info.st_ctime)
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
            # Extract title from first h1 header
            match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
            if match:
                title = match.group(1).strip()
                # Create URL-friendly filename without .md
                url_name = filename[:-3]
                blogs.append({
                    'title': title,
                    'url': url_name,
                    'ctime': ctime
                })

# Sort by creation time (newest first)
blogs.sort(key=lambda x: x['ctime'], reverse=True)

# Generate blog.md content
content = """# Blog Posts

"""

for i, blog in enumerate(blogs, 1):
    content += f"{i}. [{blog['title']}](/blog/{blog['url']}.html)\n"

# Write to blog.md
with open("content/blog.md", "w", encoding="utf-8") as f:
    f.write(content)

print(f"Created blog.md with {len(blogs)} blog posts")
