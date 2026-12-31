"""Makes web/public/guide.html from docs/GUIDE.md. Needs: pip install markdown."""
import os, re
import markdown
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
text = open(root + '/docs/GUIDE.md', encoding='utf-8').read()
slug = lambda value, separator: re.sub(r'[^\w]+', '-', value.lower()).strip('-')
md = markdown.Markdown(extensions=['tables', 'fenced_code', 'toc', 'sane_lists'], extension_configs={'toc': {'slugify': slug}})
body = md.convert(text.split('\n', 1)[1])
body = body.replace('<table>', '<div class="wide"><table>').replace('</table>', '</table></div>')
body = re.sub(r'<pre><code( class="[^"]*")?>', '<pre><button type="button">Copy</button><code>', body)
parts = ''.join(f'<a href="#{t["id"]}">{t["name"]}</a>' for t in md.toc_tokens)
page = open(root + '/tools/guide-page.html', encoding='utf-8').read()
open(root + '/web/public/guide.html', 'w', encoding='utf-8').write(page.replace('{{parts}}', parts).replace('{{body}}', body))
