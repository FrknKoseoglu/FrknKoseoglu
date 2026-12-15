// Katkıda bulunulan repoları toplar ve JSON olarak yazar (cards.py okur).
// Kaynak: başkalarına ait repolarda merge edilmiş PR'lar + GitHub'ın "contributed to" listesi.
const fs = require('fs');

module.exports = async ({ github, context, outFile }) => {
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

  fs.writeFileSync(outFile, JSON.stringify(rows.slice(0, 8), null, 1));
  return rows.length;
};
