import os
import re

projects_dir = "content/projects"
projects = []

for filename in os.listdir(projects_dir):
    if filename.endswith(".md"):
        filepath = os.path.join(projects_dir, filename)
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
            # Extract title from first h1 header
            match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
            if match:
                title = match.group(1).strip()
                # Create URL-friendly filename without .md
                url_name = filename[:-3]
                projects.append({
                    'title': title,
                    'url': url_name
                })

# Sort alphabetically by title
projects.sort(key=lambda x: x['title'])

# Generate projects.md content
content = """# Projects

"""

for i, project in enumerate(projects, 1):
    content += f"{i}. [{project['title']}](/projects/{project['url']}.html)\n"

# Write to projects.md
with open("content/projects.md", "w", encoding="utf-8") as f:
    f.write(content)

print(f"Created projects.md with {len(projects)} projects")
