const entities = {
  '&': '&amp;',
  '<': '&lt;',
  '>': '&gt;',
  '"': '&quot;',
  "'": '&#39;',
};

function escapeHtml(value) {
  return value.replace(/[&<>"']/g, (character) => entities[character]);
}

function requireText(value, field) {
  if (typeof value !== 'string' || !value.trim()) {
    throw new Error(`${field} must be a non-empty string`);
  }
  return escapeHtml(value);
}

export function renderSite(site) {
  const lang = requireText(site?.lang, 'lang');
  const title = requireText(site.title, 'title');
  const description = requireText(site.description, 'description');
  if (!Array.isArray(site.sections)) {
    throw new Error('sections must be an array');
  }
  const sections = site.sections.map((section, index) => {
    const heading = requireText(section?.heading, `sections[${index}].heading`);
    const body = requireText(section.body, `sections[${index}].body`);
    return `<section><h2>${heading}</h2><p>${body}</p></section>`;
  });

  return `<!doctype html>
<html lang="${lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="${description}">
  <title>${title}</title>
  <link rel="stylesheet" href="./style.css">
</head>
<body>
  <main>
    <div class="masthead"><strong>freeforge</strong>
    <nav class="project-links" aria-label="Project links">
    <a href="https://github.com/mdmarinato/freeforge/blob/main/guides/install.md">Setup</a>
    <a href="https://github.com/mdmarinato/freeforge/releases/latest">Downloads</a>
    <a href="https://github.com/mdmarinato/freeforge">Source</a>
  </nav>
    </div>
    <header><h1>${title}</h1><p>${description}</p></header>
    ${sections.join('\n    ')}
    <footer>
      <a href="https://github.com/mdmarinato/freeforge/archive/refs/heads/main.zip">Download source</a> ·
      <a href="https://github.com/mdmarinato/freeforge/blob/main/guides/stack.md">Oracle VPS tutorial</a> ·
      <a href="https://freeforge.mdmarinato.workers.dev/oracle-health">Check the public VPS demo</a>
    </footer>
  </main>
</body>
</html>
`;
}
