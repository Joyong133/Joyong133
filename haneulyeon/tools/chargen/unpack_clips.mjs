// unpack.mjs <in dir> <out dir>: undo EXT_meshopt_compression so the plain numpy reader can load the clips
import fs from 'fs'; import path from 'path';
import { MeshoptDecoder as D } from 'meshoptimizer';
await D.ready;
const [,, inp, out] = process.argv;
fs.mkdirSync(out, { recursive: true });
let n = 0;
for (const f of fs.readdirSync(inp).filter(f => f.endsWith('.glb'))) {
  const b = fs.readFileSync(path.join(inp, f));
  const jl = b.readUInt32LE(12);
  const j = JSON.parse(b.subarray(20, 20 + jl).toString());
  const bin = b.subarray(20 + jl + 8);
  const parts = []; let off = 0;
  for (const v of j.bufferViews) {
    const e = v.extensions && v.extensions.EXT_meshopt_compression;
    let d;
    if (e) {
      d = new Uint8Array(e.count * e.byteStride);
      D.decodeGltfBuffer(d, e.count, e.byteStride, bin.subarray(e.byteOffset || 0, (e.byteOffset || 0) + e.byteLength), e.mode, e.filter || 'NONE');
      delete v.extensions;
    } else d = bin.subarray(v.byteOffset || 0, (v.byteOffset || 0) + v.byteLength);
    v.buffer = 0; v.byteOffset = off; v.byteLength = d.length;
    const pad = Buffer.alloc((4 - d.length % 4) % 4);
    parts.push(Buffer.from(d), pad); off += d.length + pad.length;
  }
  j.buffers = [{ byteLength: off }];
  delete j.extensionsUsed; delete j.extensionsRequired;
  let js = Buffer.from(JSON.stringify(j)); js = Buffer.concat([js, Buffer.alloc((4 - js.length % 4) % 4, 0x20)]);
  const h = Buffer.alloc(20); h.write('glTF', 0); h.writeUInt32LE(2, 4); h.writeUInt32LE(28 + js.length + off, 8); h.writeUInt32LE(js.length, 12); h.writeUInt32LE(0x4E4F534A, 16);
  const h2 = Buffer.alloc(8); h2.writeUInt32LE(off, 0); h2.writeUInt32LE(0x004E4942, 4);
  fs.writeFileSync(path.join(out, f), Buffer.concat([h, js, h2, ...parts])); n++;
}
console.log(n, 'clips unpacked');
