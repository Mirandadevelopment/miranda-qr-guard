"""Offline QR payload risk analysis. Never fetches/opens the analyzed link."""
from __future__ import annotations
import ipaddress, re, unicodedata
from urllib.parse import urlparse, parse_qsl, unquote

SHORTENERS={"bit.ly","tinyurl.com","t.co","goo.gl","ow.ly","is.gd","buff.ly","cutt.ly","rebrand.ly","s.id","encurtador.dev","shorte.st","rb.gy","shorturl.at","tiny.cc","qr.ae","l.ead.me"}
OFFICIAL={"gov.br":"gov.br","instagram.com":"instagram","facebook.com":"facebook","whatsapp.com":"whatsapp","wa.me":"whatsapp","mercadolivre.com.br":"mercado livre","mercadopago.com.br":"mercado pago","pix.bcb.gov.br":"pix","bcb.gov.br":"banco central","itau.com.br":"itau","bradesco.com.br":"bradesco","santander.com.br":"santander","caixa.gov.br":"caixa","bb.com.br":"banco do brasil","nubank.com.br":"nubank","correios.com.br":"correios","shopee.com.br":"shopee","amazon.com.br":"amazon","google.com":"google","microsoft.com":"microsoft","apple.com":"apple","netflix.com":"netflix"}
BRANDS=["gov","pix","itau","bradesco","santander","caixa","nubank","bancodobrasil","instagram","facebook","whatsapp","mercadolivre","mercadopago","correios","shopee","amazon","netflix","receita","detran","inss","suporte","banco"]
LOGIN_WORDS=["login","entrar","senha","password","verificar","verificacao","confirmar","atualizar-cadastro","desbloquear","seguranca","autenticacao","2fa","token","recuperar-conta"]
PIX_WORDS=["pix","pagamento","pagar","transferencia","reembolso","estorno","saque","premio","bonus","cashback"]
DOWNLOADS={".exe",".apk",".msi",".bat",".cmd",".scr",".jar",".dmg",".pkg",".zip",".rar",".7z",".iso",".ps1",".vbs",".js"}
URL_RE=re.compile(r"(?i)\b(?:https?://|www\.)[^\s<>\"']+")

def _ev(code,sev,points,title,detail):
    return {"code":code,"severity":sev,"points":points,"title":title,"detail":detail}

def _registrable(host):
    p=host.split(".")
    if len(p)>=3 and ".".join(p[-2:]) in {"com.br","gov.br","net.br","org.br","co.uk"}:
        return ".".join(p[-3:])
    return ".".join(p[-2:]) if len(p)>=2 else host

def _is_official(host):
    reg=_registrable(host)
    return reg in OFFICIAL or any(host==d or host.endswith("."+d) for d in OFFICIAL)

def _mixed_script(s):
    scripts=set()
    for ch in s:
        if ch.isalpha():
            try: scripts.add(unicodedata.name(ch).split()[0])
            except ValueError: pass
    return len(scripts)>1, sorted(scripts)

def _pix_parse(text):
    # BR Code EMV TLV, offline only
    fields={}; i=0
    try:
        while i+4<=len(text):
            tag=text[i:i+2]; ln=int(text[i+2:i+4]); val=text[i+4:i+4+ln]
            if len(val)!=ln: break
            fields[tag]=val; i+=4+ln
    except Exception:
        return {}
    return fields if "00" in fields and ("26" in fields or "62" in fields) else {}

def analyze(raw: str) -> dict:
    text=(raw or "").strip()
    ev=[]; kind="texto"; parsed=None; host=""
    if not text:
        return {"input":"","kind":"vazio","risk":0,"safety":100,"level":"sem dados","verdict":"Cole o conteúdo do QR para analisar.","evidence":[],"parts":{},"actions":["Cole o link ou texto lido do QR."]}
    low=text.lower()
    urls=URL_RE.findall(text)
    target=urls[0].rstrip(").,;") if urls else text
    if low.startswith("wifi:"):
        kind="wifi"
        ev.append(_ev("wifi_payload","media",25,"QR de Wi-Fi","Conectar pode entrar numa rede controlada por terceiros e expor a senha da rede no próprio QR."))
        if re.search(r"(?i)P:[^;]+",text): ev.append(_ev("wifi_password","baixa",10,"Senha no QR","Quem fotografar o QR lê a senha da rede."))
    elif low.startswith(("tel:","sms:","smsto:")):
        kind="telefone/sms"; ev.append(_ev("phone_action","media",30,"Ação de telefone/SMS","O QR tenta ligar ou mandar SMS. Confira o número antes de confirmar."))
    elif low.startswith("mailto:"):
        kind="email"; ev.append(_ev("mail_action","baixa",15,"Ação de e-mail","O QR prepara um e-mail. Confira destinatário e texto antes de enviar."))
    elif low.startswith(("javascript:","data:","file:","intent:")):
        kind="esquema perigoso"; ev.append(_ev("dangerous_scheme","critica",70,"Esquema perigoso","Este tipo de conteúdo pode executar ação no aparelho. Não abra."))
    elif text.startswith("000201") and _pix_parse(text):
        kind="pix copia e cola"; f=_pix_parse(text)
        ev.append(_ev("pix_payload","media",35,"Pix copia e cola","Confira nome do recebedor e valor no app do banco antes de confirmar. QR adulterado troca o recebedor."))
        parsed={"campos":sorted(f.keys()),"recebedor_campo_59":f.get("59",""),"cidade_campo_60":f.get("60",""),"valor_campo_54":f.get("54","")}
        if not f.get("59"): ev.append(_ev("pix_no_name","alta",20,"Sem nome do recebedor","Payload Pix sem nome visível aumenta o risco de troca."))
    # URL analysis
    candidate=target if "://" in target or target.lower().startswith("www.") else ""
    if not candidate and re.fullmatch(r"(?i)[a-z0-9.-]+\.[a-z]{2,}(?:/[^\s]*)?", text):
        candidate=text
    if candidate:
        kind="url" if kind=="texto" else kind
        u=urlparse(candidate if "://" in candidate else "https://"+candidate)
        host=(u.hostname or "").lower().strip(".")
        path=unquote(u.path or ""); query=unquote(u.query or "")
        full=(host+path+"?"+query).lower()
        parsed={"scheme":u.scheme,"host":host,"domain":_registrable(host) if host else "","path":path,"query_keys":[k for k,_ in parse_qsl(u.query)],"port":u.port}
        if u.scheme=="http": ev.append(_ev("http","alta",25,"Sem HTTPS","Link http pode ser interceptado e alterado na rede."))
        if u.username or "@" in candidate.split("/")[2] if "://" in candidate else False:
            ev.append(_ev("userinfo_at","critica",45,"Arroba escondendo o destino","Texto antes do @ engana o olho; o site real é o que vem depois do @."))
        try:
            ip=ipaddress.ip_address(host)
            ev.append(_ev("ip_host","critica",45,"Endereço IP no lugar do domínio",f"Destino é o IP {ip}, padrão comum de golpe e servidor descartável."))
        except ValueError:
            pass
        if "xn--" in host:
            ev.append(_ev("punycode","alta",35,"Domínio punycode (xn--)","Pode imitar visualmente uma marca com letras de outro alfabeto."))
        mixed,scripts=_mixed_script(host)
        if mixed: ev.append(_ev("homograph","alta",35,"Letras de alfabetos misturados",f"Host mistura {', '.join(scripts)}; pode ser imitação visual de marca."))
        if _registrable(host) in SHORTENERS or host in SHORTENERS:
            ev.append(_ev("shortener","alta",30,"Link encurtado","O destino final fica escondido até abrir. QR com encurtador merece desconfiança."))
        labels=host.split(".") if host else []
        if len(labels)>=5: ev.append(_ev("many_subdomains","media",20,"Muitos subdomínios","Subdomínios em excesso escondem o domínio real no fim do endereço."))
        if host.count("-")>=3: ev.append(_ev("many_hyphens","media",15,"Muitos hífens no domínio","Domínios de golpe costumam empilhar palavras com hífen."))
        if re.search(r"\d{4,}",host): ev.append(_ev("digits_host","baixa",10,"Muitos números no domínio","Sequência longa de números é comum em domínio descartável."))
        if u.port and u.port not in (80,443): ev.append(_ev("odd_port","media",20,"Porta incomum",f"Porta {u.port} fora do padrão de site comum."))
        official=_is_official(host)
        brand_hits=[b for b in BRANDS if b in re.sub(r"[^a-z0-9]","",full)]
        if brand_hits and not official:
            ev.append(_ev("brand_impersonation","critica",45,"Marca citada fora do domínio oficial",f"Cita {', '.join(sorted(set(brand_hits))[:4])}, mas o domínio real é {_registrable(host)}, que não é o oficial."))
        if official:
            ev.append(_ev("official_domain","info",-15,"Domínio oficial conhecido",f"{_registrable(host)} está na lista local de domínios oficiais. Ainda confira o pedido na tela."))
        login=[w for w in LOGIN_WORDS if w in full]
        if login and not official: ev.append(_ev("login_lure","alta",30,"Pedido de login/senha","Palavras de login/verificação fora de domínio oficial indicam página falsa de captura."))
        pix=[w for w in PIX_WORDS if w in full]
        if pix and not official: ev.append(_ev("pix_lure","alta",25,"Apelo de Pix/pagamento","Promessa ou cobrança via Pix fora de domínio oficial é isca clássica."))
        ext=next((e for e in DOWNLOADS if path.lower().endswith(e)),None)
        if ext: ev.append(_ev("download","critica",45,"Download direto",f"O link baixa arquivo {ext}. Não instale a partir de QR."))
        if any(k.lower() in {"redirect","url","next","return","goto","dest"} for k,_ in parse_qsl(u.query)):
            ev.append(_ev("redirect_param","media",20,"Parâmetro de redirecionamento","O link pode te mandar para outro destino escondido no parâmetro."))
        if len(candidate)>180: ev.append(_ev("long_url","baixa",10,"URL muito longa","URL gigante esconde o destino e parâmetros de rastreio."))
        if "%" in candidate and len(re.findall(r"%[0-9a-fA-F]{2}",candidate))>=6:
            ev.append(_ev("encoded","media",15,"Muita codificação %XX","Codificação pesada pode esconder palavras e destino."))
    if kind=="texto" and not candidate:
        ev.append(_ev("plain_text","info",5,"Texto simples","Sem link detectado. Ainda confira se pede senha, código ou pagamento."))
        if any(w in low for w in LOGIN_WORDS+PIX_WORDS):
            ev.append(_ev("text_lure","media",25,"Texto pede ação sensível","Mesmo sem link, pedido de senha/código/Pix por QR é sinal de golpe."))
    risk=max(0,min(100,sum(e["points"] for e in ev)))
    if risk>=70: level,verdict="alto risco","Não abra, não pague e não digite senha. Trate como golpe até provar o contrário por canal oficial."
    elif risk>=40: level,verdict="risco médio","Não abra direto. Confirme no app/site oficial digitado por você."
    elif risk>=15: level,verdict="atenção","Sinais fracos. Confira domínio e pedido antes de seguir."
    else: level,verdict="baixo risco aparente","Nenhum sinal forte na análise offline. Isso não garante que é seguro."
    actions=["Não abrir o link automaticamente; esta análise é 100% offline.",
             "Se for banco/Pix/governo, feche e abra o app oficial ou digite o endereço você mesmo.",
             "Nunca digite senha, código SMS ou token vindo de QR.",
             "Em dúvida, pergunte ao estabelecimento e compare com o QR oficial impresso."]
    if kind.startswith("pix"): actions.insert(0,"No app do banco, confira nome do recebedor e valor antes de confirmar o Pix.")
    return {"input":text,"kind":kind,"risk":risk,"safety":100-risk,"level":level,"verdict":verdict,
            "evidence":sorted(ev,key=lambda e:-e["points"]),"parts":parsed or {},"actions":actions,
            "opened_link":False,"method":"offline, sem acessar o destino"}
