const test=require('node:test'),assert=require('node:assert'),fs=require('node:fs'),os=require('node:os'),path=require('node:path');
process.env.DATA_DIR=fs.mkdtempSync(path.join(os.tmpdir(),'adslop-'));
const m=require('../make.js'),page='<!DOCTYPE html><html><head></head><body><script>1</script></body></html>';
test('needs an AI key',()=>{delete process.env.ANTHROPIC_API_KEY;assert.equal(m.begin({}).error,'limit')});
test('builds, stores and caps parallel work',async()=>{process.env.ANTHROPIC_API_KEY='x';let free;const gate=new Promise(r=>free=r),slow=async()=>{await gate;return'Here:\n```html\n'+page+'\n```'};
  const a=m.begin({},slow);m.begin({},slow);assert.equal(m.begin({},slow).error,'busy');assert.equal(m.status(a.id),'making');free();await m.jobs.get(a.id).done;
  assert.equal(m.status(a.id),'ready');assert.match(fs.readFileSync(m.file(a.id),'utf8'),/^<!DOCTYPE html>.*adslop:"error".*<\/html>$/s)});
test('bad output fails cleanly',async()=>{const r=m.begin({},async()=>'sorry');await m.jobs.get(r.id).done;assert.equal(m.status(r.id),'failed')});
test('generated pages are sandboxed',()=>{const c=m.HEADERS['Content-Security-Policy'];assert.match(c,/sandbox allow-scripts;/);assert.doesNotMatch(c,/allow-same-origin|connect-src/)});
