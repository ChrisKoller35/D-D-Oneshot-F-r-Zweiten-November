import re,sys,html
src="/mnt/project-files/D&D Story vorgeschichte/Oneshot-Die-letzte-Grosstat/_Entwuerfe/Intro/Intro-fuer-die-Spieler.md"
s=open(src,encoding="utf-8").read()
a="Doch [im Frühjahr / vor einem halben Jahr] änderte"
if a in s:
    s=s.replace(a,"Doch im Frühjahr änderte")
    s=s.replace("einer Zahl, dann muss niemand nachrechnen. Im Entwurf als\n   [im Frühjahr / vor einem halben Jahr] markiert.","einer Zahl, dann muss niemand nachrechnen. Seit dem PDF vom 23.12.\n   steht «im Frühjahr» im Text (Christoph kann zurück auf «vor einem\n   halben Jahr»).")
    open(src,"w",encoding="utf-8").write(s)
body=s.split("## Fassung 1 (überarbeitet)")[1].split("\n---\n")[0].strip()
out=[]
for block in re.split(r"\n\s*\n",body):
    t=" ".join(block.split())
    m=re.fullmatch(r"\*\*(.+)\*\*",t)
    if m and len(t)<50: out.append(f"<h2>{html.escape(m.group(1))}</h2>"); continue
    t=html.escape(t); t=re.sub(r"\*\*(.+?)\*\*",r"<strong>\1</strong>",t)
    cls=' class="end"' if t=="Danach geht es los." else ""
    out.append(f"<p{cls}>{t}</p>")
page=f"""<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><style>
@page{{size:A4;margin:20mm 22mm 18mm}}
body{{font-family:'Liberation Serif',serif;font-size:11.6pt;line-height:1.42;color:#1d1a16;hyphens:auto}}
h1{{font-size:25pt;text-align:center;margin:0;letter-spacing:.04em;font-weight:bold}}
.sub{{text-align:center;font-style:italic;color:#6b5a45;margin:3pt 0 12pt;font-size:12pt}}
hr{{border:0;border-top:1px solid #9a8566;width:45%;margin:0 auto 12pt}}
h2{{font-size:13.5pt;margin:13pt 0 3pt;color:#6e2f1c;font-variant:small-caps;letter-spacing:.05em;break-after:avoid}}
p{{margin:0 0 6.5pt;text-align:justify;orphans:3;widows:3}}
p.end{{text-align:center;font-style:italic;margin-top:12pt;font-size:13pt}}
</style></head><body><h1>Schatten aus dem Norden</h1><div class="sub">Was bisher geschah</div><hr>
{chr(10).join(out)}</body></html>"""
open("/tmp/intro/intro.html","w",encoding="utf-8").write(page)
