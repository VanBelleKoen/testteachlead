import os
import re

project_dir = "content/projects"
projects = []

for filename in os.listdir(project_dir):
    if filename.endswith(".md"):
        filepath = os.path.join(project_dir, filename)
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
            # Extract frontmatter
            match = re.search(r'---\s*\ntitle:\s*(.*?)\s*\ndescription:\s*(.*?)\s*\n---', content, re.DOTALL)
            if match:
                title = match.group(1).strip()
                description = match.group(2).strip()
                # Create URL-friendly filename without .md
                url_name = filename[:-3]
                projects.append({
                    'title': title,
                    'description': description,
                    'url': url_name
                })

# Generate projects.md content
content = """
# Projects

"""

for i, project in enumerate(projects, 1):
    content += f"{i}. [{project['title']}](/projects/{project['url']}.html)\n"

# Write to projects.md
with open("content/projects.md", "w", encoding="utf-8") as f:
    f.write(content)

print(f"Created projects.md with {len(projects)} projects")
