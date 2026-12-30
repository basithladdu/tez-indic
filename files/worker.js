importScripts('tez.js');
const root = new URL('.', location.href).href, ready = Tez.load(root);
onmessage = async ({ data: { id, args, bytes, model } }) => {
  try {
    const tez = await ready, job = tez.open(args, model ? await unbase(root + 'models/' + model + '.txt') : undefined);
    let run, ms = 0;
    // pieces that end at a line, so a large file needs little memory
    const parts = [];
    for (let at = 0; at < bytes.length;) {
      let e = Math.min(at + (8 << 20), bytes.length);
      if (e < bytes.length) { const nl = bytes.lastIndexOf(10, e); e = nl > at ? nl + 1 : (bytes.indexOf(10, e) + 1 || bytes.length); }
      run = tez.lines(job, bytes.subarray(at, e)); parts.push(run.out); ms += run.ms; at = e;
      postMessage({ id, done: at / bytes.length });
    }
    tez.x.tez_close(job);
    postMessage({ id, out: new Blob(parts), ms });
  } catch (e) { postMessage({ id, error: e.message }); }
};
