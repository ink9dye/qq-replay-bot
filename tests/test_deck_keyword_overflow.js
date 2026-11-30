const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
class Node {
  constructor(){this.children=[];this.dataset={};this.attrs={};this.classList={add(){}};this.value='';this.parentElement={after(){}};}
  append(...v){this.children.push(...v)}
  replaceChildren(...v){this.children=v}
  setAttribute(k,v){this.attrs[k]=v}
  getAttribute(k){return this.attrs[k]}
  removeAttribute(k){delete this.attrs[k]}
  addEventListener(){} before(){} after(){} focus(){}
}
const input=new Node(),source=new Node();input.id='opdeck';input.value='混沌';input.attrs.list='names';
source.options=Array.from({length:113},(_,i)=>({value:'混沌'+i}));
const context={URLSearchParams,WeakMap,MutationObserver:class{observe(){}},document:{readyState:'loading',
  getElementById:id=>id==='opdeck'?input:source,createElement:()=>new Node(),createTextNode:s=>s,addEventListener(){}},window:{}};
vm.createContext(context);vm.runInContext(fs.readFileSync('bot/statistics_autocomplete.js','utf8'),context);
const picks=new Set(['旧范围卡组']);let message='';
const batch=context.window.StatisticsAutocomplete.deckBatch('opdeck',picks,()=>{},new Node(),s=>message=s);
batch.tools.children[0].onclick();
assert.equal(picks.size,0);assert.equal(input.value,'混沌');assert.equal(batch.exact(),false);
const params=new URLSearchParams();batch.append(params,'opponent',JSON.stringify);
assert.equal(params.get('opponent'),'"混沌"');assert.match(message,/113/);
console.log('113 historical names retain one keyword condition; no over-limit rejection.');
