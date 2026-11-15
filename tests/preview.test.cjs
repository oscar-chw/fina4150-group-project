const assert = require('node:assert/strict');
const fs = require('node:fs');
const test = require('node:test');
const vm = require('node:vm');

class Element {
  constructor() {
    this.children = [];
    this.textContent = '';
    this.value = '';
    this.dataset = {};
    this.events = {};
  }
  append(...children) { this.children.push(...children); }
  replaceChildren(...children) { this.children = children; }
  insertRow() { return this.insertCell(); }
  insertCell() { const child = new Element(); this.append(child); return child; }
  setAttribute() {}
  focus() {}
  querySelector() { return this.children[1]; }
  addEventListener(event, handler) { this.events[event] = handler; }
}

function boot(html) {
  const fields = Object.fromEntries([...html.matchAll(/ id="([\w-]+)"/g)]
    .map(([,id]) => [id,new Element()]));
  const [,payload,script] = html.match(/<script id="payload" type="application\/json">([^]*?)<\/script>\s*<script>([^]*?)<\/script>/);
  fields.payload.textContent = payload;
  for (const [id,value] of Object.entries({strike:100,vol:.25,fix:12})) fields[id].value = value;
  vm.runInNewContext(script, {document:{
    querySelector: key => fields[key.slice(1)],
    getElementById: key => fields[key],
    createElement: () => new Element(),
  }});
  return {fields, data:JSON.parse(payload)};
}
const html = fs.readFileSync('preview.html','utf8');

test('all 60 scenarios show the right price and uncertainty', () => {
  const {fields, data} = boot(html);
  for (const item of data.study.grid) {
    const {k,sigma,n} = item.contract;
    fields.strike.value = k;
    fields.vol.value = sigma;
    fields.fix.value = n;
    fields.vol.events.change();
    const scenario = k === 100 && sigma === .25 && n === 12 ? data.study.base : item;
    assert.equal(fields.prices.children[1].children[1].textContent, scenario.cv.price.toFixed(4));
    assert.equal(fields.prices.children[1].children[3].textContent,
      '[' + scenario.cv.ci95.map(x=>x.toFixed(4)).join(', ') + ']');
    assert.match(fields.chart.innerHTML, /<svg /);
  }
});

test('graph filters, follows an edge and resolves source links', () => {
  const {fields, data} = boot(html);
  assert.equal(fields.nodes.children.length,41);
  assert.equal(fields.references.children.length,Object.keys(data.refs).length);
  fields.query.value = 'risk-neutral measure';
  fields.query.events.input();
  assert.equal(fields.nodes.children.length,1);
  fields.nodes.children[0].events.click();
  assert.equal(fields.detail.children[1].textContent,'Risk-neutral measure');
  const related = fields.detail.children[4].children
    .map(x => x.children[0]).find(x => x.textContent.includes('Exact GBM'));
  related.events.click();
  assert.equal(fields.detail.children[1].textContent,'Exact GBM at fixings');
  assert.ok(fields.detail.children[5].children[0].href.startsWith('https:'));
});
