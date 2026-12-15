// README'deki "Katkıda Bulunduğum Repolar" bölümünü günceller.
// Kaynak: başkalarına ait repolarda merge edilmiş PR'lar + GitHub'ın "contributed to" listesi.
const fs = require('fs');

module.exports = async ({ github, context }) => {
  const login = context.repo.owner;
  const repos = new Map();
  const add = (full, data) => {
    const cur = repos.get(full) || { prs: 0 };
    repos.set(full, { ...cur, ...data, prs: cur.prs + (data.prs || 0) });
  };

  // 1) Başkalarının repolarında merge edilmiş PR'lar
  const q = `author:${login} type:pr is:merged -user:${login}`;
  for (let page = 1; page <= 5; page++) {
    const { data } = await github.rest.search.issuesAndPullRequests({ q, per_page: 100, page });
    for (const item of data.items) {
      const full = item.repository_url.replace('https://api.github.com/repos/', '');
      add(full, { prs: 1 });
    }
    if (data.items.length < 100) break;
  }

  // 2) GitHub'ın son bir yıllık "katkıda bulunulan repolar" listesi
  const gql = await github.graphql(`
    query($login: String!) {
      user(login: $login) {
        repositoriesContributedTo(first: 50, includeUserRepositories: false,
          contributionTypes: [COMMIT, PULL_REQUEST, REPOSITORY]) {
          nodes { nameWithOwner }
        }
      }
    }`, { login });
  for (const n of gql.user.repositoriesContributedTo.nodes) add(n.nameWithOwner, {});

  // Repo bilgileri
  const rows = [];
  for (const full of repos.keys()) {
    const [owner, repo] = full.split('/');
    if (owner.toLowerCase() === login.toLowerCase()) continue;
    try {
      const { data } = await github.rest.repos.get({ owner, repo });
      if (data.private) continue;
      rows.push({ full, desc: data.description || '', stars: data.stargazers_count,
        lang: data.language || '', prs: repos.get(full).prs });
    } catch (_) { /* silinmiş veya erişilemeyen repo */ }
  }
  rows.sort((a, b) => b.prs - a.prs || b.stars - a.stars);

  const esc = (s) => s.replace(/\|/g, '\\|').replace(/\r?\n/g, ' ');
  let out;
  if (rows.length === 0) {
    out = '_Henüz listelenecek açık kaynak katkı yok._';
  } else {
    out = '| Repo | Açıklama | ⭐ | Merge edilen PR |\n| --- | --- | --- | --- |\n' +
      rows.slice(0, 15).map((r) =>
        `| [${r.full}](https://github.com/${r.full}) | ${esc(r.desc)} | ${r.stars} | ` +
        (r.prs ? `[${r.prs}](https://github.com/${r.full}/pulls?q=is%3Apr+is%3Amerged+author%3A${login})` : '-') + ' |'
      ).join('\n');
  }

  const file = 'README.md';
  const readme = fs.readFileSync(file, 'utf8');
  const start = '<!-- CONTRIBUTIONS:START -->';
  const end = '<!-- CONTRIBUTIONS:END -->';
  const next = readme.replace(new RegExp(`${start}[\\s\\S]*?${end}`), `${start}\n${out}\n${end}`);
  fs.writeFileSync(file, next);
  return rows.length;
};
