# Miranda QR Guard

**Check a QR code before you open it. Offline, local, no link is ever opened.**
By **Allan Miranda (Mirandadeveloper)**, Magé, RJ, Brazil. Version **0.2.1**.

Paste the text/link read from a QR code and get a risk score (0–100), plain-language
evidence, decoded parts, what to do next, local history and a risk chart.

It flags: fake brand domains (bank/Pix/gov/social cited outside the official domain),
IP-address hosts, punycode/homograph lookalikes, URL shorteners, `@` destination tricks,
login/Pix lures, direct downloads (.apk/.exe/...), odd ports, redirect parameters,
dangerous schemes (`javascript:`, `data:`), Wi-Fi QR payloads and Pix copia-e-cola
payloads (receiver name/value fields decoded offline).

Added in 0.2.0: **your own digital footprint audit**. With your explicit consent
that the username is yours (or authorized), it generates public profile/search
links for 18 platforms plus an exposure checklist (old accounts, location,
public contact, privacy, unique passwords/2FA, leaks, impersonators, document
photos, bio links). It is links-only manual review inspired by the public
username-OSINT concept, with original code: **no scraping, no platform
fetching, no login attempts, and no tracking third parties**. A generated link
does not prove an account is yours.

## Who it is for

Anyone who receives a Pix, bill, delivery, Wi-Fi or "support" QR code and
wants to check it before paying or signing in; anyone serving customers who
needs to show, on screen, why a QR code looks suspicious; and anyone
reviewing where their own username appears in public.

**Full step-by-step tutorial in Portuguese: [docs/tutorial.md](docs/tutorial.md)**
(installation, daily use, worked examples, limits and FAQ).

## How it works

1. Point your phone camera at the QR code but do not tap open. Copy the
   address/text the phone shows first.
2. Paste it into Miranda QR Guard and run the analysis.
3. Read the score and the evidence: 0-29 low, 30-59 caution, 60-100 high
   risk. For bank, Pix and government, close everything and open the
   official app yourself.
4. Use "copy summary" to show someone else the result without opening the
   link.

Safe fictional examples to try: `https://bit.ly/example`,
`http://192.168.0.1/login`, `https://banco-seguro-exemplo.com/pix`.

## Windows: start here

1. Download the ZIP, extract it fully.
2. Double-click **`INICIAR.bat`**. It finds Python 3.10+ or installs official
   Python 3.12 (winget, then python.org fallback), then opens the local app.
3. If Windows Smart App Control blocks the downloaded `.bat`: right-click it,
   Properties, tick **Unblock** if present, Apply, double-click again.
   Never disable the security control to run this.

## Manual run

```sh
python -m miranda_qr_guard serve            # http://127.0.0.1:8771/
python -m miranda_qr_guard analyze "https://bit.ly/example"
python -m miranda_qr_guard footprint mirandadeveloper --consent
python -m miranda_qr_guard footprint mirandadeveloper --consent --json
python -m miranda_qr_guard --version
python -m unittest discover -s tests -v
```

No external dependencies. Python 3.10+. Binds `127.0.0.1` only.
History stays local in `.miranda-qr-guard/history.json`.

## FAQ

**Does it need internet?** Only for the first install if Python is missing.
After that everything runs offline.

**Does it open the suspicious link to test it?** No. Never. That is the
core rule of the program.

**The score was low. Can I pay safely?** Not on the score alone. Check the
receiver name and amount inside your bank app before confirming any Pix.

**Can I audit someone else's username?** No. The footprint audit requires
your consent that the username is yours or authorized, and only generates
links for manual review.

**How do I update?** Download the new version, extract it to a new folder
and run `INICIAR.bat`. Changes are listed in [CHANGELOG.md](CHANGELOG.md).

## Honest limits

Offline heuristics only: it never fetches the destination, so it cannot see where a
shortener finally lands or whether a page changed after printing. A low score is
**not** a safety guarantee. For bank/Pix/government, always open the official app
yourself. Camera QR decoding inside the app is a next step; today you paste the
text your camera/reader shows without tapping open.

## Português

Cole o conteúdo do QR antes de abrir. O Miranda QR Guard analisa **offline**,
sem abrir o link suspeito, e mostra risco de 0 a 100, evidências em linguagem
simples, partes decodificadas, o que fazer, histórico local e gráfico.
Detecta domínio falso de banco/Pix/governo, IP no lugar do domínio, punycode,
encurtador, truque do `@`, pedido de login/senha, download direto, QR de Wi-Fi
e Pix copia e cola. No Windows, extraia o ZIP e dê dois cliques em `INICIAR.bat`;
ele instala o Python oficial se faltar e abre o sistema local.
Score baixo não garante segurança: banco, Pix e governo só pelo app oficial.
Na auditoria da sua pegada digital gera links públicos do seu
username e checklist de exposição, só com seu consentimento, sem scraping e
sem rastrear terceiros: quem abre cada link e confere é você.

## Versions

See [CHANGELOG.md](CHANGELOG.md). MIT license, see [LICENSE](LICENSE).

Tutorial completo passo a passo em português: [docs/tutorial.md](docs/tutorial.md).
