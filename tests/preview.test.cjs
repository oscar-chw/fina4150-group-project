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
  for (const [id,value] of Object.entries({case:1,vol:.20})) fields[id].value = value;
  vm.runInNewContext(script, {document:{
    querySelector: key => fields[key.slice(1)],
    getElementById: key => fields[key],
    createElement: () => new Element(),
  }});
  return {fields, data:JSON.parse(payload)};
}
const html = fs.readFileSync('preview.html','utf8');

test('all nine scenarios display all six model and estimator prices', () => {
  const {fields, data} = boot(html);
  for (const result of [...data.study.base,...data.study.stress]) {
    fields.case.value = result.case;
    fields.vol.value = result.vol;
    fields.vol.events.change();
    assert.equal(fields.prices.children.length,6);
    for (const [index, value] of Object.values(result.models).entries()) {
      const rows=fields.prices.children.slice(index*3,index*3+3);
      for (const [methodIndex,method] of ['plain','antithetic','control'].entries()) {
        const row=rows[methodIndex];
        assert.equal(row.children[2].textContent,value[method].price.toFixed(4));
        assert.equal(row.children[3].textContent,value[method].se.toFixed(4));
      }
    }
    assert.match(fields.bench.textContent, new RegExp(result.constant_reference.toFixed(4)));
  }
});

test('graph filters, follows a barrier schedule edge and resolves sources', () => {
  const {fields, data} = boot(html);
  assert.equal(fields.nodes.children.length,data.graph.nodes.length);
  assert.equal(fields.references.children.length,Object.keys(data.refs).length);
  fields.query.value = 'discrete observations';
  fields.query.events.input();
  assert.equal(fields.nodes.children.length,1);
  fields.nodes.children[0].events.click();
  assert.equal(fields.detail.children[1].textContent,'Discrete observations');
  const related=fields.detail.children[4].children
    .map(x => x.children[0]).find(x => x.textContent.includes('step-up barrier'));
  related.events.click();
  assert.equal(fields.detail.children[1].textContent,'Case 2: step-up barrier');
  assert.ok(fields.detail.children[5].children[0].href.startsWith('https:'));
});
