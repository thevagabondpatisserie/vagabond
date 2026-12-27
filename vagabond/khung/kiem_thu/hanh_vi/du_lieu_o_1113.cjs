/* Máy chủ giả của các ca UI: gọi phép Python thật, không chép quyền sang JS. */
const {execFileSync}=require('child_process'),path=require('path');
const cwd=path.resolve(__dirname,'../../../..');
function tinh(vai=[],context={}){
 return JSON.parse(execFileSync('python3',['-B','-c',
  'import json,sys; from vagabond.danh_ba_o import DANH_BA,bo_cuc,o_chung,tinh_o; d=json.load(sys.stdin); print(json.dumps({"nhom":bo_cuc(),"chung":o_chung(),"ten":{o["ma"]:o["ten"] for o in DANH_BA},"ma":tinh_o(d["vai"],d["context"])}))'],
 {cwd,input:JSON.stringify({vai,context}),encoding:'utf8'}));
}
module.exports={tinh};
