# 🎅 Papai Edital — Fly.io Hack-mas 2026

Personal agent that lives on a Fly.io **Sprite** and watches
[`brennoaugustopersonal/concursos-br-data`](https://github.com/brennoaugustopersonal/concursos-br-data)
— an open dataset of Brazilian public-exam notices (editais) with official sources.

It reads GitHub issues/PRs through a **Sprites connector**, so the GitHub
OAuth token never enters the Sprite, and serves a gloriously tacky
Christmas-sweater triage page: open issues vs PRs, labels, links, JSON API
at `/api/report`, health at `/health`. Stdlib-only Python, zero dependencies.

## Run on a Sprite
1. Fly dashboard → org → **Connectors** → add **GitHub**, approve OAuth.
2. Connector → **Access Configuration**: grant your Sprite, save (deny-by-default).
3. `fly sprites create -o <org> papai-edital --skip-console`
4. Copy `agent.py` in, then inside the Sprite:
   `sprite-env connectors find github` (expect connected)
   `sprite-env service register http --port 8080 -- python3 agent.py`

## Local
`python3 agent.py` → http://localhost:8080 (connector status shows
`connector-not-found` outside a Sprite, by design).
Tests: `cd tests && python3 -m unittest -v`
