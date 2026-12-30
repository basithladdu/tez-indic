importScripts('tez.js')
const library = Tez.load('')
let timer, run, data, job, total
onmessage = async ({data: {id, action, lang, task}}) => {
  clearTimeout(timer)
  run = id
  if (action === 'stop') return
  const lib = await library
  if (id !== run) return
  if (action === 'prepare') {
    const bytes = new Uint8Array(await (await fetch('t/' + lang + '.txt')).arrayBuffer())
    if (id !== run) return
    data = bytes
    const args = [task, '-l', lang]
    if (task === 'script_convert') args.push('-t', lang === 'ta' ? 'hi' : 'ta')
    job = lib.jobs[args] ??= lib.open(args)
    const sample = td.decode(data)
    postMessage({id, size:data.length, chars:[...sample].length, sample:sample.slice(0,500)})
    return
  }
  total = 0
  function slice() {
    const end = performance.now() + 20
    do {
      lib.lines(job, data)
      total += data.length
    } while (performance.now() < end)
    postMessage({id, bytes:total})
    timer = setTimeout(slice, 0)
  }
  slice()
}
