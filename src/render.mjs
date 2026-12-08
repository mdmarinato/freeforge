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
    <header><h1>${title}</h1><p>${description}</p></header>
    ${sections.join('\n    ')}
    <footer><a href="https://github.com/mdmarinato/freeforge/fork">Fork freeforge on GitHub</a> · <a href="./oracle-health">Test Oracle connection</a></footer>
  </main>
</body>
</html>
`;
}
