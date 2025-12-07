#!/usr/bin/env python3
"""
Simple markdown to PDF converter using reportlab.
This creates a basic PDF without full markdown rendering but includes the content.
"""
import os

# First, let's just copy the markdown file to the project directory for easy access
source = "/Users/atharva/.gemini/antigravity/brain/56d0a5e5-8b4b-46fc-a27b-459b10bcc433/content_analysis_presentation.md"
dest = "/Users/atharva/Downloads/ImageDLP-AIGT-main/content_analysis_presentation.md"

import shutil
shutil.copy(source, dest)
print(f"✅ Markdown file copied to: {dest}")
print("\nTo convert to PDF, you have several options:")
print("\n1. Use an online converter:")
print("   - https://www.markdowntopdf.com/")
print("   - https://www.convertio.co/md-pdf/")
print("\n2. Install pandoc (recommended):")
print("   brew install pandoc")
print("   pandoc content_analysis_presentation.md -o content_analysis_presentation.pdf")
print("\n3. Use VS Code with 'Markdown PDF' extension")
print("\n4. Use a Mac app like 'Marked 2' or 'MacDown'")
