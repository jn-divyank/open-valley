import fs from 'node:fs';
const dir = process.argv[2];
for (const m of process.argv.slice(3)) { const f = `${dir}/${m}/${m}.gltf`; if (!fs.existsSync(f)) continue; const g = JSON.parse(fs.readFileSync(f)); const out = [];
  g.nodes.forEach((n) => { if (n.mesh == null) return; const me = g.meshes[n.mesh]; out.push(`  ${n.name} t=${(n.translation || []).map((v) => v.toFixed(1))} s=${n.scale ? 1 : 0} r=${n.rotation ? 1 : 0}: ` + me.primitives.map((p) => { const mt = g.materials[p.material]; const a = g.accessors[p.attributes.POSITION]; return `${mt.name}[${mt.alphaMode || 'O'}] tri=${g.accessors[p.indices].count / 3 | 0} y=${a.min[1].toFixed(2)}..${a.max[1].toFixed(2)} w=${(a.max[0] - a.min[0]).toFixed(2)}x${(a.max[2] - a.min[2]).toFixed(2)}`; }).join(' | ')); });
  console.log(m + '\n' + out.slice(0, 8).join('\n') + (out.length > 8 ? `\n  ...${out.length} nodes` : '')); }
