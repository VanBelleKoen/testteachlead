import os
import re
from datetime import datetime

blog_dir = "content/blog"
blogs = []

for filename in os.listdir(blog_dir):
    if filename.endswith(".md"):
        filepath = os.path.join(blog_dir, filename)
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
            # Extract frontmatter
            match = re.search(r'---\s*\ntitle:\s*["\'](.*?)["\']\s*\ndescription:.*?\npubDate:\s*["\'](.*?)["\']', content, re.DOTALL)
            if match:
                title = match.group(1)
                pub_date = match.group(2)
                # Create URL-friendly filename without .md
                url_name = filename[:-3]
                blogs.append({
                    'title': title,
                    'date': pub_date,
                    'url': url_name,
                    'datetime': datetime.strptime(pub_date, '%Y-%m-%d')
                })

# Sort by date (newest first)
blogs.sort(key=lambda x: x['datetime'], reverse=True)

# Generate blog.md content
content = """
# Blog Posts

"""

for i, blog in enumerate(blogs, 1):
    content += f"{i}. [{blog['title']}](/blog/{blog['url']}.html) - {blog['date']}\n"

# Write to blog.md
with open("content/blog.md", "w", encoding="utf-8") as f:
    f.write(content)

print(f"Created blog.md with {len(blogs)} blog posts")
