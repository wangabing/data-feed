const feedList = document.querySelector('#feed-list');
const itemCount = document.querySelector('#item-count');
window.__feedItems = [];

async function loadFeed() {
  for (const source of ['data/feed.json', '/api/feed']) {
    try {
      const response = await fetch(source, { headers: { Accept: 'application/json' } });
      if (!response.ok) continue;
      const payload = await response.json();
      if (Array.isArray(payload.items)) { renderFeed(payload.items); return; }
    } catch (error) {
      // GitHub Pages has no local API. Try the static data first and fall back to API locally.
    }
  }
  feedList.innerHTML = '<div class="empty-card"><strong>还没有可展示的作品</strong><span>在本地 Studio 导入一条 FEED 内容后，再同步到静态数据。</span></div>';
}

function renderFeed(items) {
  window.__feedItems = items;
  itemCount.textContent = String(items.length).padStart(2, '0');
  feedList.innerHTML = items.map((item, index) => `
    <article class="feed-card ${index === 0 ? 'is-featured' : ''}" data-slug="${escapeHtml(item.slug)}">
      <div class="card-index">${String(index + 1).padStart(2, '0')}</div>
      <div class="card-topline"><span>${escapeHtml(item.cover_kicker || item.category || 'AI SIGNAL')}</span><span>${formatDate(item.published_at || item.created_at)}</span></div>
      <div class="card-content"><div class="card-category">${escapeHtml(item.category || '未分类')}</div><h2>${escapeHtml(item.title)}</h2><p>${escapeHtml(item.subtitle || item.summary || '')}</p></div>
      <div class="card-bottom"><div class="tag-list">${(item.tags || []).slice(0, 3).map(tag => `<span>${escapeHtml(tag)}</span>`).join('')}</div><button class="open-card" type="button" aria-label="打开 ${escapeHtml(item.title)}">阅读作品 <span>↗</span></button></div>
    </article>`).join('');
  feedList.querySelectorAll('.open-card').forEach(button => button.addEventListener('click', event => openReader(event.currentTarget.closest('.feed-card').dataset.slug)));
}

function openReader(slug) {
  const item = window.__feedItems.find(entry => entry.slug === slug);
  if (!item) return;
  const overlay = document.createElement('div');
  overlay.className = 'reader-overlay';
  overlay.innerHTML = `<div class="reader" role="dialog" aria-modal="true" aria-label="${escapeHtml(item.title)}"><button class="reader-close" type="button" aria-label="关闭">×</button><div class="reader-head"><span>${escapeHtml(item.cover_kicker || item.category || 'AI SIGNAL')}</span><span>${formatDate(item.published_at || item.created_at)}</span></div><h2>${escapeHtml(item.title)}</h2><p class="reader-subtitle">${escapeHtml(item.subtitle || item.summary || '')}</p><div class="reader-pages">${(item.pages || []).map((page, index) => renderPage(page, index)).join('')}</div><div class="reader-sources"><span>来源</span>${(item.sources || []).length ? item.sources.map(source => `<a href="${escapeAttribute(source.url)}" target="_blank" rel="noreferrer">${escapeHtml(source.name || source.url)} ↗</a>`).join('') : '<em>本作品为工作流示例，后续内容将绑定真实来源。</em>'}</div></div>`;
  document.body.appendChild(overlay);
  document.body.classList.add('reader-open');
  const close = () => { overlay.remove(); document.body.classList.remove('reader-open'); };
  overlay.querySelector('.reader-close').addEventListener('click', close);
  overlay.addEventListener('click', event => { if (event.target === overlay) close(); });
  const escape = event => { if (event.key === 'Escape') { close(); document.removeEventListener('keydown', escape); } };
  document.addEventListener('keydown', escape);
}

function renderPage(page, index) {
  const type = page.type || 'text';
  return `<section class="reader-page page-${escapeHtml(type)}"><div class="page-number">${String(index + 1).padStart(2, '0')}</div><div class="page-eyebrow">${escapeHtml(page.eyebrow || type)}</div><h3>${escapeHtml(page.title || '')}</h3><p>${escapeHtml(page.body || '')}</p>${page.stat ? `<strong class="page-stat">${escapeHtml(page.stat)}</strong>` : ''}${page.sources?.length ? `<div class="page-source-list">${page.sources.map(source => `<a href="${escapeAttribute(source.url)}" target="_blank" rel="noreferrer">${escapeHtml(source.name || source.url)}</a>`).join('')}</div>` : ''}</section>`;
}

function formatDate(value) {
  if (!value) return '未发布';
  return new Intl.DateTimeFormat('zh-CN', { year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date(value));
}

function escapeHtml(value) { return String(value ?? '').replace(/[&<>'"]/g, character => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', "'": '&#039;', '"': '&quot;' }[character])); }
function escapeAttribute(value) { return escapeHtml(value).replace(/`/g, '&#096;'); }

loadFeed();
