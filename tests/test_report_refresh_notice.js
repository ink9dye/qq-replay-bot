const {test}=require('node:test');
const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs');
const source=fs.readFileSync('bot/statistics_refresh.js','utf8');
function setup(failed){
  const label={textContent:''},status={textContent:''};
  const note={dataset:{},style:{},querySelector:()=>label,append(){},replaceChildren(){}};
  const element=()=>({style:{},setAttribute(){},removeAttribute(){},append(){}});
  const response={status:failed?503:200,ok:!failed,clone(){return this;},
    json:async()=>({code:'query_timeout',error:'计算超时'}),headers:{get:()=>null}};
  const context={URL,Date,DOMException,clearInterval(){},setInterval(){return 1;},
    location:{href:'http://localhost/statistics/cards-report',origin:'http://localhost'},
    document:{addEventListener(){},createElement:element,getElementById:id=>id==='status'?status:note},
    sessionStorage:{getItem:()=>null,setItem(){}}};
  context.window={fetch:async()=>response};vm.createContext(context);vm.runInContext(source,context);
  return {context,status,label};
}
test('timeout identifies the existing table as the previous result',async()=>{
  const s=setup(true);await assert.rejects(s.context.window.fetch('/statistics/api/card-report'));
  assert.match(s.status.textContent,/上次成功结果/);
});
test('successful report returns normally',async()=>{
  const s=setup(false);assert.equal((await s.context.window.fetch('/statistics/api/card-report')).status,200);
});
