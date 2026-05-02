import markdown
from typing import Optional
from .link_service import LinkService


class MarkdownParser:
    def __init__(self, link_service: LinkService = None):
        if link_service is None:
            link_service = LinkService()
        self.link_service = link_service
        self.md = markdown.Markdown(
            extensions=[
                'extra',
                'tables',
                'codehilite',
                'toc',
                'fenced_code',
                'meta',
                'nl2br',
                'sane_lists'
            ],
            output_format='html5'
        )
    
    def parse_to_html(self, content: str, process_links: bool = True) -> str:
        if not content:
            return ''
        processed_content = content
        if process_links:
            processed_content = self.link_service.replace_links_for_preview(content, style='html')
        try:
            self.md.reset()
            html = self.md.convert(processed_content)
        except Exception:
            html = f'<p>{processed_content}</p>'
        return html
    
    def get_full_html_page(self, content: str, custom_css: str = None) -> str:
        html_content = self.parse_to_html(content)
        
        default_css = '''
        <style>
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
                line-height: 1.6;
                color: #e0e0e0;
                background-color: #1e1e1e;
                padding: 20px;
                max-width: 900px;
                margin: 0 auto;
            }
            h1, h2, h3, h4, h5, h6 {
                color: #ffffff;
                margin-top: 1.5em;
                margin-bottom: 0.5em;
                font-weight: 600;
            }
            h1 { font-size: 2em; border-bottom: 1px solid #333; padding-bottom: 0.3em; }
            h2 { font-size: 1.5em; border-bottom: 1px solid #333; padding-bottom: 0.3em; }
            h3 { font-size: 1.25em; }
            p { margin: 1em 0; }
            a { color: #64b5f6; text-decoration: none; }
            a:hover { text-decoration: underline; }
            a.internal-link.exists { color: #81c784; }
            a.internal-link.not-exists { color: #e57373; }
            code {
                background-color: #2d2d2d;
                padding: 0.2em 0.4em;
                border-radius: 3px;
                font-family: 'Fira Code', 'Consolas', monospace;
                font-size: 0.9em;
            }
            pre {
                background-color: #2d2d2d;
                padding: 16px;
                border-radius: 6px;
                overflow-x: auto;
                margin: 1em 0;
            }
            pre code {
                background-color: transparent;
                padding: 0;
            }
            blockquote {
                border-left: 4px solid #4caf50;
                margin: 1em 0;
                padding: 0.5em 1em;
                color: #9e9e9e;
                background-color: #252525;
            }
            ul, ol { padding-left: 2em; margin: 1em 0; }
            li { margin: 0.5em 0; }
            table {
                border-collapse: collapse;
                width: 100%;
                margin: 1em 0;
            }
            th, td {
                border: 1px solid #333;
                padding: 8px 12px;
                text-align: left;
            }
            th { background-color: #2d2d2d; font-weight: 600; }
            tr:nth-child(even) { background-color: #252525; }
            hr { border: 0; border-top: 1px solid #333; margin: 2em 0; }
            img { max-width: 100%; border-radius: 4px; }
            .task-list-item { list-style-type: none; }
            .task-list-item input[type="checkbox"] { margin-right: 0.5em; }
        </style>
        '''
        
        css = custom_css if custom_css else default_css
        
        return f'''
        <!DOCTYPE html>
        <html lang="zh-CN">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Markdown Preview</title>
            {css}
        </head>
        <body>
            {html_content}
        </body>
        </html>
        '''
    
    def extract_outline(self, content: str) -> list:
        import re
        pattern = r'^(#{1,6})\s+(.+)$'
        matches = re.findall(pattern, content, re.MULTILINE)
        outline = []
        for level, text in matches:
            outline.append({
                'level': len(level),
                'text': text.strip()
            })
        return outline
