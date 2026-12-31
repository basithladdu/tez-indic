// Opens the page and the guide in Chrome's, Firefox's and Safari's engines, on a desktop and a phone size, and tries every part.
// Usage: node page.js https://tez.wedevit.in [ENGINE ...], after npm install playwright and npx playwright install
const playwright = require('playwright')
const [site, ...engines] = process.argv.slice(2)
let bad = 0
const ok = (what, good) => { console.log(good ? 'ok  ' : 'FAIL', what); if (!good) bad++ }
const fits = p => p.evaluate(() => document.documentElement.scrollWidth <= innerWidth)
;(async () => {
  for (const engine of engines.length ? engines : ['chromium', 'firefox', 'webkit']) {
    const browser = await playwright[engine].launch()
    for (const [size, width, height] of [['desktop', 1440, 900], ['phone', 390, 844]]) {
      const n = `${engine} ${size}:`
      const p = await (await browser.newContext({ viewport: { width, height }, hasTouch: size === 'phone' })).newPage()
      const errors = []
      p.on('pageerror', e => errors.push(e.message))
      await p.goto(site + '/'); await p.waitForTimeout(4000)
      ok(`${n} fits`, await fits(p))
      const at = await p.textContent('#ours')
      ok(`${n} the race runs (${at})`, /m$/.test(at) && at !== '0 cm')
      await p.click('#hold'); ok(`${n} pause`, await p.textContent('#hold') === 'Play')
      for (const b of await p.locator('[data-os]').all()) {
        await b.click(); const os = await b.getAttribute('data-os')
        ok(`${n} ${os}`, (await p.textContent('#pip')).endsWith(os + '.whl'))
      }
      await p.fill('#in', 'नमस्ते दुनिया'); await p.click('#w-te')
      ok(`${n} Hindi to Telugu`, await p.inputValue('#in') === 'నమస్తే దునియా')
      await p.click('#w-hi'); ok(`${n} and back`, await p.inputValue('#in') === 'नमस्ते दुनिया')
      const film = await p.evaluate(async () => {
        const v = document.querySelector('video'); if (!v) return 'none'
        v.muted = true; await v.play().catch(() => {}); await new Promise(r => setTimeout(r, 2500))
        return v.error ? 'error ' + v.error.message : v.readyState > 1 ? 'plays' : 'state ' + v.readyState
      })
      ok(`${n} film ${film}`, film === 'plays')
      await p.goto(site + '/guide#7-check-it-yourself'); await p.waitForTimeout(1000)
      ok(`${n} guide`, await fits(p) && await p.evaluate(() => scrollY > 1000))
      ok(`${n} no errors ${errors.slice(0, 3).join(' | ')}`, !errors.length)
    }
    await browser.close()
  }
  console.log(bad, 'bad'); process.exit(bad ? 1 : 0)
})()
