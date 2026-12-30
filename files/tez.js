// The Blood build of the library (tez.wasm.txt is that file in base64). Used by the page and by worker.js.
const te = new TextEncoder(), td = new TextDecoder();
const unbase = async path => {
  const r = await fetch(path);
  if (!r.ok) throw Error('Could not load ' + path);
  return Uint8Array.from(atob(await r.text()), c => c.charCodeAt(0));
};
class Tez {
  static async load(root) {
    const t = new Tez();
    t.root = root;
    t.x = (await WebAssembly.instantiate(await unbase(root + 'tez.wasm.txt'))).instance.exports;
    t.x.__wasm_call_ctors();
    t.jobs = {};
    return t;
  }
  put(bytes) {
    const p = this.x.blood_alloc(Math.max(bytes.length, 1), 16);
    if (!p) throw Error('Not enough memory for this file');
    new Uint8Array(this.x.memory.buffer).set(bytes, p);
    return p;
  }
  open(args, model = new Uint8Array()) {
    const a = te.encode(args.join('\n')), pa = this.put(a), pm = this.put(model), why = this.put(new Uint8Array(300));
    const job = this.x.tez_open(pa, a.length, pm, model.length, why, 300);
    const text = td.decode(new Uint8Array(this.x.memory.buffer, why, 300)).split('\0')[0];
    this.x.blood_free(pa, a.length || 1); this.x.blood_free(pm, model.length || 1); this.x.blood_free(why, 300);
    if (!job) throw Error(text || 'Could not start');
    return job;
  }
  // one text, on the page's own thread
  text(args, s) {
    const key = args.join('\n'), job = this.jobs[key] ??= this.open(args), d = te.encode(s), p = this.put(d);
    let room = d.length * 4 + 64, out = this.x.blood_alloc(room, 16);
    let n = Number(this.x.tez_run(job, p, d.length, out, room));
    if (n > room) { this.x.blood_free(out, room); room = n; out = this.x.blood_alloc(room, 16); n = Number(this.x.tez_run(job, p, d.length, out, room)); }
    const r = td.decode(new Uint8Array(this.x.memory.buffer, out, n));
    this.x.blood_free(out, room); this.x.blood_free(p, d.length || 1);
    return r;
  }
  // a file: one text a line. Answers the bytes and the milliseconds spent inside the library
  lines(job, d) {
    const p = this.put(d), size = this.x.blood_alloc(8, 16), t0 = performance.now();
    const h = this.x.tez_lines(job, p, d.length, size);
    const n = Number(new DataView(this.x.memory.buffer).getBigUint64(size, true));
    if (!h) throw Error('This file is not UTF-8 text');
    const out = this.x.blood_alloc(Math.max(n, 1), 16);
    if (!out) throw Error('Not enough memory for this file');
    this.x.tez_take(h, out, n);
    const ms = performance.now() - t0, r = new Uint8Array(this.x.memory.buffer).slice(out, out + n);
    this.x.blood_free(out, n || 1); this.x.blood_free(size, 8); this.x.blood_free(p, d.length || 1);
    return { out: r, ms };
  }
}
