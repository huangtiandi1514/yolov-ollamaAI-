// 农业平台 H5 端到端自测脚本 v3（带步骤日志）
import * as pw from 'playwright';
import { randomBytes } from 'node:crypto';
const adminUser = process.env.TEST_ADMIN;
const adminPass = process.env.TEST_ADMIN_PASSWORD;
if (!adminUser || !adminPass) throw new Error('请设置 TEST_ADMIN 和 TEST_ADMIN_PASSWORD');

const testUser = process.env.TEST_USER;
const testPass = process.env.TEST_PASSWORD;
if (!testUser || !testPass) throw new Error('请设置 TEST_USER 和 TEST_PASSWORD');
const signupPassword = randomBytes(18).toString('hex');
const BASE = 'http://localhost:5173';
const OUT_DIR = './test-shots';
const fs = await import('fs');
fs.mkdirSync(OUT_DIR, { recursive: true });

const results = [];
function log(name, ok, extra = '') {
  results.push({ name, ok, extra });
  console.log((ok ? 'PASS' : 'FAIL') + ' | ' + name + (extra ? ' | ' + extra : ''));
}

const browser = await pw.chromium.launch({ headless: true });
const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
const consoleErrors = [];
page.on('console', (m) => { if (m.type() === 'error') consoleErrors.push(m.text()); });
page.on('pageerror', (e) => consoleErrors.push('PAGEERROR: ' + e.message));

async function shot(name) {
  await page.screenshot({ path: OUT_DIR + '/' + name + '.png' });
}

async function goto(url, wait = 2500) {
  await page.goto(url, { waitUntil: 'networkidle', timeout: 30000 });
  await page.waitForTimeout(wait);
}

async function fillByNth(n, value) {
  const loc = page.locator('input.uni-input-input').nth(n);
  await loc.waitFor({ state: 'visible', timeout: 10000 });
  await loc.fill(value);
}

async function login(username, password, stepTag) {
  console.log('  [step] ' + stepTag + ': goto login');
  await goto(BASE + '/#/pages/login/login', 1500);
  const inputs = await page.locator('input.uni-input-input').count();
  console.log('  [step] ' + stepTag + ': uni-input count=' + inputs + ' url=' + page.url());
  if (inputs < 2) {
    console.log('  [step] body=' + (await page.evaluate(() => document.body.innerText)).slice(0, 200));
  }
  await fillByNth(0, username);
  await fillByNth(1, password);
  console.log('  [step] ' + stepTag + ': clicking login-btn');
  await page.click('button.login-btn, .login-btn', { timeout: 10000 });
  await page.waitForTimeout(2500);
}

try {
  await goto(BASE + '/', 3500);
  const homeText = await page.evaluate(() => document.body.innerText);
  log('首页加载', homeText.includes('智慧农业信息服务平台') && homeText.includes('最新农业资讯'));
  await shot('01-home');

  await page.click('text=探索资讯');
  await page.waitForTimeout(2500);
  log('新闻列表', (await page.evaluate(() => document.body.innerText)).includes('农业政策'));
  await page.click('.news-card >> nth=0');
  await page.waitForTimeout(2500);
  log('新闻详情', (await page.evaluate(() => document.body.innerText)).includes('相关文章'));

  await page.goto(BASE + '/#/pages/community/index', { waitUntil: 'networkidle' });
  await page.waitForTimeout(2500);
  log('社区列表', (await page.evaluate(() => document.body.innerText)).includes('经验交流'));
  await page.click('.post-card >> nth=0');
  await page.waitForTimeout(2500);
  log('帖子详情', (await page.evaluate(() => document.body.innerText)).includes('点赞'));

  await login(testUser, testPass, 'user');
  await page.goto(BASE + '/#/pages/profile/index', { waitUntil: 'networkidle' });
  await page.waitForTimeout(2500);
  const profileText = await page.evaluate(() => document.body.innerText);
  log('用户登录+个人中心', profileText.includes('退出登录'), profileText.slice(0, 60));
  await shot('06-profile');

  await page.goto(BASE + '/#/pages/community/publish', { waitUntil: 'networkidle' });
  await page.waitForTimeout(1500);
  await fillByNth(0, 'E2E 自动化测试帖');
  await page.locator('textarea').fill('这是一条由自动化脚本发布的测试帖子内容，用于验证发帖、评论、点赞、收藏、历史等完整流程。');
  await page.click('.submit-btn');
  await page.waitForTimeout(3500);
  const pubText = await page.evaluate(() => document.body.innerText);
  log('发帖跳转详情', pubText.includes('E2E 自动化测试帖'), pubText.slice(0, 60));
  await shot('07-post-published');

  await page.click('.action-item >> nth=0');
  await page.waitForTimeout(1500);
  log('点赞', (await page.evaluate(() => document.body.innerText)).includes('已点赞'));

  await page.locator('input.uni-input-input').nth(0).fill('自动化测试评论');
  await page.click('.send-btn');
  await page.waitForTimeout(2500);
  log('发表评论', (await page.evaluate(() => document.body.innerText)).includes('自动化测试评论'));

  await page.click('.action-item >> nth=1');
  await page.waitForTimeout(1500);
  log('收藏', (await page.evaluate(() => document.body.innerText)).includes('已收藏'));

  await page.goto(BASE + '/#/pages/profile/history', { waitUntil: 'networkidle' });
  await page.waitForTimeout(2500);
  log('浏览历史', (await page.evaluate(() => document.body.innerText)).includes('E2E 自动化测试帖'));
  await shot('08-history');

  await page.goto(BASE + '/#/pages/profile/favorites', { waitUntil: 'networkidle' });
  await page.waitForTimeout(2500);
  log('我的收藏列表', (await page.evaluate(() => document.body.innerText)).includes('E2E 自动化测试帖'));

  await login(adminUser, adminPass, 'admin');
  await page.goto(BASE + '/#/pages-admin/index/index', { waitUntil: 'networkidle' });
  await page.waitForTimeout(2500);
  const adminText = await page.evaluate(() => document.body.innerText);
  log('管理后台', adminText.includes('用户管理') && adminText.includes('用户总数'));
  await shot('09-admin-dashboard');

  await page.click('text=用户管理');
  await page.waitForTimeout(2500);
  log('用户管理', (await page.evaluate(() => document.body.innerText)).includes('设为管理') && (await page.evaluate(() => document.body.innerText)).includes('搜索用户名'));

  await page.goto(BASE + '/#/pages-admin/news/index', { waitUntil: 'networkidle' });
  await page.waitForTimeout(2500);
  log('新闻管理', (await page.evaluate(() => document.body.innerText)).includes('新增新闻'));

  await page.goto(BASE + '/#/pages-admin/statistics/index', { waitUntil: 'networkidle' });
  await page.waitForTimeout(2500);
  log('数据统计', (await page.evaluate(() => document.body.innerText)).includes('新闻分类分布'));
  await shot('11-admin-statistics');

  await login(testUser, testPass, 'deny');
  await page.goto(BASE + '/#/pages-admin/index/index', { waitUntil: 'networkidle' });
  await page.waitForTimeout(2000);
  log('普通用户访问后台被拒', (await page.evaluate(() => document.body.innerText)).includes('无权限访问'));

  await page.goto(BASE + '/#/pages/register/register', { waitUntil: 'networkidle' });
  await page.waitForTimeout(1500);
  const uname = 'e2euser' + Date.now().toString().slice(-6);
  await fillByNth(0, uname);
  await fillByNth(1, 'E2E用户');
  await fillByNth(2, signupPassword);
  await fillByNth(3, signupPassword);
  await page.click('.register-btn');
  await page.waitForTimeout(3000);
  await page.goto(BASE + '/#/pages/profile/index', { waitUntil: 'networkidle' });
  await page.waitForTimeout(2500);
  const afterReg = await page.evaluate(() => document.body.innerText);
  log('注册并自动登录', afterReg.includes('E2E用户') && !afterReg.includes('未登录'));
  await shot('13-register');
} catch (e) {
  log('脚本异常', false, e.message.split('\n')[0]);
  console.log('  URL:', page.url());
  try {
    console.log('  BODY:', (await page.evaluate(() => document.body.innerText)).slice(0, 200));
    await shot('error-state');
  } catch (e2) {}
}

console.log('--- CONSOLE ERRORS ---');
consoleErrors.slice(0, 20).forEach((x) => console.log(x));
console.log('--- SUMMARY ---');
const pass = results.filter((r) => r.ok).length;
console.log('PASS: ' + pass + ' / ' + results.length);
await browser.close();
process.exit(pass === results.length ? 0 : 1);
