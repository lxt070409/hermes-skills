/**
 * Playwright 自动化演示脚本
 * 用法: node templates/demo-script.mjs
 * 功能: 导航 → 搜索 → 提取结果 → 截图 → Cookie → 多标签页
 */

import { chromium } from 'playwright';

const CHROME_PATH = '/usr/bin/google-chrome';

const CONFIG = {
  headless: true,          // true=后台, false=可见窗口(需xvfb)
  viewport: { width: 1280, height: 800 },
  locale: 'zh-CN',
  timeout: 30000,
};

async function main() {
  console.log('🎭 Launching browser...');

  const browser = await chromium.launch({
    executablePath: CHROME_PATH,
    headless: CONFIG.headless,
    args: [
      '--no-sandbox',
      '--disable-setuid-sandbox',
      '--disable-dev-shm-usage',
    ],
  });

  const context = await browser.newContext({
    viewport: CONFIG.viewport,
    locale: CONFIG.locale,
  });

  const page = await context.newPage();

  try {
    // 1. Navigate
    await page.goto('https://www.bing.com', {
      waitUntil: 'networkidle',
      timeout: CONFIG.timeout,
    });

    // 2. Search
    await page.locator('input[name="q"]').fill('Playwright browser automation');
    await page.locator('input[name="q"]').press('Enter');
    await page.waitForLoadState('networkidle');

    // 3. Extract results
    const results = await page.locator('#b_results .b_algo').all();
    console.log(`Found ${results.length} results:`);
    for (const [i, r] of results.entries()) {
      const title = await r.locator('h2 a').textContent();
      const link  = await r.locator('h2 a').getAttribute('href');
      console.log(`  ${i + 1}. ${title}`);
      console.log(`     ${link}`);
    }

    // 4. Screenshot
    await page.screenshot({ path: 'screenshot.png' });
    console.log('\n📸 Screenshot saved: screenshot.png');

    // 5. Page metadata
    const info = await page.evaluate(() => ({
      title: document.title,
      url: location.href,
      linkCount: document.querySelectorAll('a').length,
    }));
    console.log(`   Title: ${info.title}`);
    console.log(`   Links: ${info.linkCount}`);

    // 6. Cookies
    const cookies = await context.cookies();
    console.log(`   Cookies: ${cookies.length}`);

    // 7. New tab
    const page2 = await context.newPage();
    await page2.goto('https://www.bilibili.com', { waitUntil: 'domcontentloaded' });
    console.log('   Opened new tab: bilibili.com');
    await page2.close();

  } catch (err) {
    console.error('❌ Error:', err.message);
  } finally {
    await browser.close();
    console.log('\n🎵 Done. Browser closed.');
  }
}

main();
