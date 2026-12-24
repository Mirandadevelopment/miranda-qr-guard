"""Auditoria de pegada digital do proprio usuario.

Inspirado no conceito publico de ferramentas OSINT de username, com codigo
original e escopo defensivo: apenas gera links publicos para o dono conferir
manualmente. Nao faz scraping, nao acessa as plataformas, nao tenta login e
nao deve ser usado para rastrear terceiros.
"""
from __future__ import annotations

import re
from urllib.parse import quote, quote_plus

_USERNAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,38}$")
_SENSITIVE_DIGITS_RE = re.compile(r"^\d{11}$|^\d{14}$")

# (nome, categoria, modelo de URL publica, observacao)
_PLATFORMS = [
    ("GitHub", "codigo", "https://github.com/{u}", "Perfil e repositorios publicos."),
    ("GitLab", "codigo", "https://gitlab.com/{u}", "Perfil publico."),
    ("dev.to", "codigo", "https://dev.to/{u}", "Artigos e perfil publicos."),
    ("Instagram", "social", "https://www.instagram.com/{u}/", "Confira foto, bio, destaques e localizacao."),
    ("TikTok", "social", "https://www.tiktok.com/@{u}", "Confira videos, bio e links."),
    ("X", "social", "https://x.com/{u}", "Confira posts antigos e midia."),
    ("YouTube", "video", "https://www.youtube.com/@{u}", "Canal publico pelo identificador."),
    ("Twitch", "video", "https://www.twitch.tv/{u}", "Canal e paineis publicos."),
    ("Reddit", "comunidade", "https://www.reddit.com/user/{u}/", "Historico publico de posts e comentarios."),
    ("Telegram", "mensagem", "https://t.me/{u}", "So abre se houver username publico."),
    ("Medium", "conteudo", "https://medium.com/@{u}", "Textos e perfil publicos."),
    ("Pinterest", "conteudo", "https://www.pinterest.com/{u}/", "Pastas e perfil publicos."),
    ("Spotify", "musica", "https://open.spotify.com/user/{u}", "Playlists publicas."),
    ("Steam", "jogos", "https://steamcommunity.com/id/{u}", "Perfil publico personalizado."),
    ("LinkedIn (busca)", "trabalho", "https://www.linkedin.com/search/results/all/?keywords={q}", "Busca manual, pode pedir login."),
    ("Google (busca exata)", "busca", "https://www.google.com/search?q=%22{q}%22", "Resultados publicos indexados."),
    ("Bing (busca exata)", "busca", "https://www.bing.com/search?q=%22{q}%22", "Resultados publicos indexados."),
    ("DuckDuckGo (busca exata)", "busca", "https://duckduckgo.com/?q=%22{q}%22", "Resultados publicos indexados."),
]

CHECKLIST = [
    {"id": "contas_antigas", "priority": "alta", "title": "Contas antigas esquecidas",
     "action": "Abra cada link, confirme se a conta e sua e apague ou tranque o que nao usa mais."},
    {"id": "foto_nome", "priority": "media", "title": "Foto e nome repetidos",
     "action": "Mesma foto e mesmo username em tudo facilita cruzar sua identidade. Varie onde fizer sentido."},
    {"id": "localizacao", "priority": "alta", "title": "Localizacao e rotina",
     "action": "Remova bairro, escola, trabalho, placas e horarios de rotina de posts e bios publicas."},
    {"id": "contato_publico", "priority": "alta", "title": "Telefone e e-mail publicos",
     "action": "Tire telefone pessoal e e-mail principal de bios; use canal comercial separado."},
    {"id": "privacidade", "priority": "alta", "title": "Privacidade das contas",
     "action": "Deixe pessoal privado, revise seguidores, marcacoes, stories e quem pode comentar ou baixar."},
    {"id": "senha_2fa", "priority": "critica", "title": "Senha unica e 2FA",
     "action": "Senha diferente por conta, gerenciador de senhas e verificacao em duas etapas ligada."},
    {"id": "vazamentos", "priority": "alta", "title": "Vazamentos conhecidos",
     "action": "Confira seu e-mail apenas em servicos oficiais/reconhecidos de alerta e troque senhas vazadas."},
    {"id": "imitadores", "priority": "media", "title": "Perfis imitadores",
     "action": "Procure variacoes do seu username, denuncie imitador na plataforma e avise seus contatos."},
    {"id": "documentos_fotos", "priority": "critica", "title": "Documentos em fotos",
     "action": "Apague fotos com documento, cracha, boleto, placa, chave ou tela de banco, mesmo borradas."},
    {"id": "links_bio", "priority": "media", "title": "Links da bio",
     "action": "Confira para onde cada link aponta hoje; dominio vencido pode virar golpe com seu nome."},
]


def normalize_username(raw: str) -> str:
    username = str(raw or "").strip().lstrip("@").strip()
    if not username:
        raise ValueError("Informe seu username.")
    if "@" in username or "/" in username or " " in username:
        raise ValueError("Use so o username, sem e-mail, link ou espacos.")
    if _SENSITIVE_DIGITS_RE.match(username):
        raise ValueError("Nao use CPF/CNPJ ou documento como username nesta auditoria.")
    if not _USERNAME_RE.match(username):
        raise ValueError("Username invalido: use letras, numeros, ponto, underline ou hifen (ate 39 caracteres).")
    return username


def audit_footprint(username: str, consent: bool = False, answers: dict | None = None) -> dict:
    """Gera links e checklist. Nenhuma URL e acessada por esta funcao."""
    if consent is not True:
        raise PermissionError(
            "Consentimento necessario: confirme que o username e seu ou que voce tem autorizacao do dono."
        )
    user = normalize_username(username)
    answers = answers or {}
    links = []
    for name, category, template, note in _PLATFORMS:
        url = template.format(u=quote(user, safe="._-"), q=quote_plus(user))
        links.append({"platform": name, "category": category, "url": url, "note": note,
                      "checked_by_app": False})
    checklist = []
    for item in CHECKLIST:
        entry = dict(item)
        entry["done"] = bool(answers.get(item["id"], False))
        checklist.append(entry)
    done = sum(1 for item in checklist if item["done"])
    return {
        "username": user,
        "consent_confirmed": True,
        "mode": "links_only_manual_review",
        "scraping": False,
        "fetched_platforms": False,
        "links": links,
        "checklist": checklist,
        "summary": {
            "platform_links": len(links),
            "checklist_total": len(checklist),
            "checklist_done": done,
            "checklist_remaining": len(checklist) - done,
        },
        "warnings": [
            "Use apenas no seu username ou com autorizacao expressa do dono.",
            "Link existir nao prova que a conta e sua; confira manualmente antes de agir.",
            "Nao tente entrar, recuperar ou testar senha em conta que nao seja sua.",
            "A ferramenta nao acessa as plataformas: quem abre cada link e voce.",
        ],
        "next_steps": [
            "Abra os links um por um e marque o que e seu, o que e imitador e o que nao existe.",
            "Corrija primeiro os itens criticos e altos do checklist.",
            "Repita a auditoria depois de trocar foto, bio ou username.",
        ],
    }
