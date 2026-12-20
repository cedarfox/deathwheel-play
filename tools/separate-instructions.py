"""Move the existing player instructions to their own page without rewriting them."""
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'web'
path=root/'index.html';html=path.read_text(encoding='utf-8')
start=html.index('<section id="instructions">')
end=html.index('</section>',start)+len('</section>')
instructions=html[start:end]
guide='''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Death Wheel — How to play</title><link rel="stylesheet" href="style.css"></head>
<body class="guide-page"><header><div><h1>DEATH WHEEL</h1><p>How to play · Harry James Fox · © 1985 Foxware</p></div></header><main><p>Your game remains open in its original tab or window.</p><aside>'''+instructions+'''</aside></main><footer>Death Wheel by Harry James Fox · © 1985 Foxware</footer></body></html>'''
(root/'instructions.html').write_text(guide,encoding='utf-8',newline='\n')
html=html[:start]+html[end:]
html=html.replace('<a href="#instructions">Instructions</a>','<a href="instructions.html" target="_blank" rel="noopener noreferrer">How to play</a>')
path.write_text(html,encoding='utf-8',newline='\n')
print('Moved unchanged player instructions into instructions.html')
