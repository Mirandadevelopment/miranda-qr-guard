import argparse, json, sys
from . import __version__
from .analyzer import analyze
from .footprint import audit_footprint
from .webapp import serve
def main(argv=None):
    p=argparse.ArgumentParser(prog="miranda-qr-guard",description="Analise offline de QR/link suspeito, sem abrir o destino.")
    p.add_argument("--version",action="version",version=f"Miranda QR Guard {__version__}")
    sub=p.add_subparsers(dest="cmd")
    a=sub.add_parser("analyze"); a.add_argument("text",nargs="+"); a.add_argument("--json",action="store_true")
    s=sub.add_parser("serve"); s.add_argument("--port",type=int,default=8771); s.add_argument("--no-browser",action="store_true")
    f=sub.add_parser("footprint",help="Auditoria do seu username: gera links publicos, sem scraping")
    f.add_argument("username"); f.add_argument("--consent",action="store_true",help="Confirma que o username e seu ou autorizado")
    f.add_argument("--json",action="store_true")
    args=p.parse_args(argv)
    if args.cmd=="analyze":
        r=analyze(" ".join(args.text))
        print(json.dumps(r,ensure_ascii=False,indent=2) if args.json else f"Risco {r['risk']}/100 ({r['level']}): {r['verdict']}")
        return 2 if r["risk"]>=70 else 0
    if args.cmd=="footprint":
        try: r=audit_footprint(args.username,consent=args.consent)
        except (PermissionError,ValueError) as e:
            print(f"Erro: {e}",file=sys.stderr); return 2
        if args.json: print(json.dumps(r,ensure_ascii=False,indent=2))
        else:
            print(f"Pegada digital de @{r['username']}: {r['summary']['platform_links']} links para conferir manualmente (sem scraping).")
            for link in r["links"]: print(f"- {link['platform']}: {link['url']}")
            print("Checklist:")
            for item in r["checklist"]: print(f"[ ] ({item['priority']}) {item['title']}: {item['action']}")
        return 0
    serve(port=getattr(args,"port",8771),open_browser=not getattr(args,"no_browser",False)); return 0
if __name__=="__main__": sys.exit(main())
