# Changelog

All notable changes to Miranda QR Guard, by Allan Miranda (Mirandadeveloper).
Format: Keep a Changelog. Versioning: Semantic Versioning.

## [Unreleased]
- Camera QR decoding inside the app, with the same never-open rule.

## [0.2.1] - 2026-12-24
### Added
- Full step-by-step tutorial in Portuguese at `docs/tutorial.md`: Windows
  installation, Smart App Control unblock steps, daily use, safe fictional
  examples, footprint audit, history/privacy, honest limits and FAQ.
- README expanded with who it is for, how it works, examples and FAQ,
  linking to the tutorial.

## [0.2.0] - 2026-12-24
### Added
- Own digital footprint audit, inspired by the public username-OSINT concept
  with original code: consent-gated generation of public profile/search links
  for 18 platforms, for manual review by the account owner.
- Exposure checklist: old accounts, repeated photo/name, location/routine,
  public contact, privacy settings, unique passwords/2FA, known leaks,
  impersonators, document photos and bio links, with priorities.
- Web UI section and CLI `footprint USERNAME --consent [--json]`.
- Safety limits in code and UI: no scraping, no platform fetching, no login
  attempts, no third-party tracking, document numbers rejected as username.
- Tests for consent gate, links-only mode, checklist answers, invalid input
  and the `/api/footprint` endpoint.

## [0.1.0] - 2026-12-23
### Added
- Offline QR/link risk analyzer: fake brand domains, IP hosts, punycode and
  mixed-script homographs, shorteners, `@` tricks, login/Pix lures, direct
  downloads, odd ports, redirect parameters, dangerous schemes.
- Wi-Fi QR and Pix copia-e-cola (BR Code) payload decoding, offline.
- Local web app on 127.0.0.1: paste, score gauge, evidence, decoded parts,
  action checklist, copyable summary, history, risk chart, JSON export.
- The analyzed link is never opened or fetched.
- `INICIAR.bat` one-click launcher: finds Python 3.10+ or installs official
  Python 3.12 via winget/python.org, then starts the app.
- CLI `analyze`/`serve`/`--version`, README in English with Portuguese section.
- Automated tests for analyzer rules and the local server.
