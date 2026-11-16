'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
// DOM mínimo. A execução do app real verifica persistência e texto do pedido.
const nodes = new Map();
const node = () => ({classList:{add(){},remove(){}},append(){},replaceChildren(){},setAttribute(){}});
const context = vm.createContext({
  window:{addEventListener(){}},
  document:{querySelector(selector){if(!nodes.has(selector))nodes.set(selector,node());return nodes.get(selector);},querySelectorAll(){return [];},createElement:node,body:{dataset:{}}},
  localStorage:{getItem(){return null;}},
  fetch:()=>new Promise(()=>{}),
  crypto:require('node:crypto').webcrypto,
  setTimeout,clearTimeout,innerWidth:1600,
});
vm.runInContext(fs.readFileSync('central/app.js','utf8'),context);
for(const engine of ['remotion','hyperframes','blender','both','all']) {
  context.input = {version:1,engine,selected:[],blocks:[{id:'fixture-1',engine:'blender',title:'Peça 3D'}],patterns:[]};
  const roundtrip=JSON.parse(vm.runInContext('JSON.stringify(validate(JSON.parse(JSON.stringify(input))))',context));
  assert.equal(roundtrip.engine,engine);
  assert.equal(roundtrip.blocks[0].engine,'blender');
  context.input=roundtrip;
  const request=vm.runInContext('state=validate(input); request()',context);
  assert.match(request,/Concat é o editor da montagem final/);
  assert.match(request,/Motor: Blender/);
  if(engine==='all')assert.match(request,/personagens e textos 3D/);
  if(engine==='both')assert.match(request,/Divida as cenas entre Remotion e HyperFrames/);
}
context.input={version:1,engine:'all',selected:[],blocks:[],patterns:[{id:'saved',name:'Fixture',plan:{version:1,engine:'blender',selected:[],blocks:[]}}]};
assert.equal(JSON.parse(vm.runInContext('JSON.stringify(validate(input))',context)).patterns[0].plan.engine,'blender');
assert.equal(vm.runInContext('blank().engine',context),'all');
console.log('Motores, blocos, templates e pedido: OK');
