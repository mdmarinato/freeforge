# FreeForge

FreeForge is a lightweight toolkit for deploying static websites on free hosting tiers. Version 0.1.0 generates a single page from a JSON file using Node.js without external dependencies.

## Assistente de publicação

Na pasta do projeto, execute `python3 freeforge.py` (no Windows, `py freeforge.py`). Escolha as etapas por número. O cadastro é feito no GitHub. Cole apenas a URL pública da sua cópia no terminal. O assistente mantém o projeto selecionado durante a sessão.

## Build and preview

Use Node.js 22 or newer. Python 3 is optional for local preview.

1. Edit `site.json`. Set the page language (`lang`, such as `pt-BR`), title, description, and an ordered `sections` array. Each section has a `heading` and `body`. Use an empty array for a page with no sections.
2. Run `npm run build` to generate `dist/index.html` and `dist/style.css`. Content from the JSON file is rendered as plain text.
3. Run `npm run preview` and visit `http://localhost:3000` to check the page.
4. Upload `dist/` to a static host, or configure its build command as `npm run build` and its publish directory as `dist`.

Run `npm test` to check rendering, HTML escaping, and input validation.

## Project references

[Plait](https://github.com/devashishdxt/plait) inspired composing the page from sections and escaping text by default. [litehtml-rs](https://github.com/franzos/litehtml-rs) would be relevant for generating image previews from HTML. [lit-html-rs](https://github.com/richardanaya/lit-html-rs) illustrates DOM updates from WebAssembly, which could be relevant for an interactive editor. FreeForge uses its own renderer in this release.

## Publicação do guia

Rode `npm run pages` para atualizar os arquivos em `docs/`. GitHub Pages usa a pasta /docs da branch main.

Para depois: diretório voluntário dos sites criados, com endereço público e link para o projeto de origem.
