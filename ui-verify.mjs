import { createRequire } from 'module';
const abs = 'C:/Users/dadao/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright/index.js';
const pw = createRequire(abs)('playwright');
const OUT = 'C:/Users/dadao/OneDrive/文档/ChatGPT/玉米网站/agriculture-platform/ui-shots';
const fs = await import('fs');
fs.mkdirSync(OUT, { recursive: true });
const browser = await pw.chromium.launch({ headless: true, executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' });
const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
const errors = [];
page.on('pageerror', (e) => errors.push(e.message));
page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });

async function goto(url, wait = 3500) {
  await page.goto(url, { waitUntil: 'networkidle', timeout: 30000 });
  await page.waitForTimeout(wait);
}

const results = [];
function check(name, cond, extra) {
  results.push({ name, ok: cond });
  console.log((cond ? 'PASS' : 'FAIL') + ' | ' + name + (extra ? ' | ' + extra : ''));
}

// 首页
await goto('http://localhost:5173/');
const home = await page.evaluate(() => {
  const hero = document.querySelector('.hero');
  const hs = hero ? getComputedStyle(hero) : null;
  const stat = document.querySelector('.stat-card');
  const ss = stat ? getComputedStyle(stat) : null;
  const btn = document.querySelector('.hero-btn.primary');
  const bs = btn ? getComputedStyle(btn) : null;
  return {
    heroBg: hs ? hs.backgroundImage : '',
    heroRadius: hs ? hs.borderRadius : '',
    statRadius: ss ? ss.borderRadius : '',
    statShadow: ss ? ss.boxShadow.slice(0, 50) : '',
    btnBg: bs ? bs.backgroundImage : '',
    btnRadius: bs ? bs.borderRadius : '',
    hasBadge: !!document.querySelector('.hero-badge'),
    statCount: document.querySelectorAll('.stat-card').length,
    text: document.body.innerText.slice(0, 120),
  };
});
check('首页 Hero 渐变+徽章', home.heroBg.includes('gradient') && home.hasBadge);
check('首页 4 个统计卡', home.statCount === 4, 'count=' + home.statCount);
check('首页 统计卡圆角+阴影', parseFloat(home.statRadius) > 10 && home.statShadow !== 'none');
check('首页 按钮渐变胶囊', home.btnBg.includes('gradient') && parseFloat(home.btnRadius) > 100);
await page.screenshot({ path: OUT + '/01-home.png' });

// 新闻列表
await goto('http://localhost:5173/#/pages/news/index');
const news = await page.evaluate(() => {
  const card = document.querySelector('.news-card');
  const cs = card ? getComputedStyle(card) : null;
  const tag = document.querySelector('.news-card .tag');
  const ts = tag ? getComputedStyle(tag) : null;
  return {
    cardRadius: cs ? cs.borderRadius : '',
    cardShadow: cs ? cs.boxShadow.slice(0, 40) : '',
    tagBg: ts ? ts.backgroundColor : '',
    tagRadius: ts ? ts.borderRadius : '',
    tagColor: ts ? ts.color : '',
    newsCount: document.querySelectorAll('.news-card').length,
  };
});
check('新闻卡圆角', parseFloat(news.cardRadius) > 10);
check('新闻分类胶囊标签', parseFloat(news.tagRadius) > 100 && news.tagBg === 'rgb(220, 252, 231)');
check('新闻列表有数据', news.newsCount > 0, 'count=' + news.newsCount);
await page.screenshot({ path: OUT + '/02-news.png' });

// 社区
await goto('http://localhost:5173/#/pages/community/index');
const comm = await page.evaluate(() => {
  const card = document.querySelector('.post-card');
  const cs = card ? getComputedStyle(card) : null;
  return {
    radius: cs ? cs.borderRadius : '',
    count: document.querySelectorAll('.post-card').length,
    fab: !!document.querySelector('.fab'),
  };
});
check('帖子卡圆角', parseFloat(comm.radius) > 10);
check('帖子列表+发布按钮', comm.count > 0 && comm.fab);
await page.screenshot({ path: OUT + '/03-community.png' });

// 登录
await goto('http://localhost:5173/#/pages/login/login');
const login = await page.evaluate(() => {
  const card = document.querySelector('.form-card');
  const cs = card ? getComputedStyle(card) : null;
  const circle = document.querySelector('.logo-circle');
  return {
    cardRadius: cs ? cs.borderRadius : '',
    cardShadow: cs ? cs.boxShadow.slice(0, 40) : '',
    circle: !!circle,
    inputs: document.querySelectorAll('.input-wrap').length,
  };
});
check('登录卡片+图标输入框', parseFloat(login.cardRadius) > 12 && login.circle && login.inputs === 2);
await page.screenshot({ path: OUT + '/04-login.png' });

// 管理后台
await page.locator('input.uni-input-input').nth(0).fill('admin');
await page.locator('input.uni-input-input').nth(1).fill('admin123456');
await page.click('button.login-btn, .login-btn');
await page.waitForTimeout(2500);
await goto('http://localhost:5173/#/pages-admin/index/index');
const admin = await page.evaluate(() => {
  const cards = document.querySelectorAll('.stat-card').length;
  const chart = document.querySelector('.bar-chart');
  return { cards, chart: !!chart, text: document.body.innerText.includes('数据统计') };
});
check('管理后台统计卡+图表', admin.cards >= 4 && admin.chart);
await page.screenshot({ path: OUT + '/05-admin.png' });

console.log('--- CONSOLE/PAGE ERRORS ---');
errors.slice(0, 10).forEach((x) => console.log(x));
console.log('--- SUMMARY ---');
const pass = results.filter((r) => r.ok).length;
console.log('PASS: ' + pass + '/' + results.length + ' -> ' + OUT);
await browser.close();
process.exit(pass === results.length ? 0 : 1);
