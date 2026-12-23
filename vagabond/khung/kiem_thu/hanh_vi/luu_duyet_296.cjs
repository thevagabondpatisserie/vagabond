/* #296: chạy hàm xử lý thật; không coi DOM giả là UAT trên site. */
const fs = require('fs'), vm = require('vm'), path = require('path'), assert = require('assert');
const bep = path.resolve(__dirname, '../../../public/js/bep');
function ham(src, ten) {
  let a = src.indexOf('async function ' + ten + '(');
  if (a < 0) a = src.indexOf('function ' + ten + '(');
  assert(a >= 0, ten);
  let n = 0;
  for (let i = src.indexOf('{', a); i < src.length; i++) {
    if (src[i] === '{') n++;
    if (src[i] === '}' && --n === 0) return src.slice(a, i + 1);
  }
  throw Error('Thiếu đóng hàm ' + ten);
}
(async () => {
  for (const loi of [false, true]) {
    const goi = [], bao = [], di = [];
    const c = vm.createContext({PB_PT:'Tiền mặt',PB_DOI_PT:0,d:{name:'SI296'},docO:()=>'',
      busy:()=>{},toast:m=>bao.push(m),go:()=>di.push(1),scrPosDs:()=>{},
      api:async (m,p)=>{goi.push(m);if(loi)throw Error('Thiếu khách công nợ');return {ok:1};}});
    vm.runInContext(ham(fs.readFileSync(path.join(bep,'10-bill-quay.js'),'utf8'),'luuVe'),c);
    await c.luuVe(true);
    assert.deepStrictEqual(goi,['vagabond.ban_hang.pos_luu_don']);
    assert.strictEqual(di.length,loi ? 0 : 1);
    assert(bao[0].includes(loi ? 'Thiếu khách công nợ' : 'Đã lưu đơn nháp'));
  }
  // v607 Codex #493 vòng 5: Lưu đơn, Chốt chỉ gửi doi_pt=1 khi thu ngân VỪA bấm chip phương thức.
  for (const [doi, mong] of [[0, 0], [1, 1]]) {
    const thamSo = [];
    const c = vm.createContext({PB_PT:'Tiền mặt',PB_DOI_PT:doi,d:{name:'SI607'},docO:()=>'',
      busy:()=>{},toast:()=>{},go:()=>{},scrPosDs:()=>{},api:async (m,p)=>{thamSo.push(p);return {ok:1};}});
    vm.runInContext(ham(fs.readFileSync(path.join(bep,'10-bill-quay.js'),'utf8'),'luuVe'),c);
    await c.luuVe(true); await c.luuVe(false);
    assert.deepStrictEqual(thamSo.map(p=>p.doi_pt),[mong,mong]);
  }
  for (const truong of ['xong','loi','huy','api']) {
    const goi=[],bao=[];
    const c=vm.createContext({hoiChu:async()=>truong==='huy'?null:'Đồng ý',
      api:async()=>{goi.push(1);if(truong==='api')throw Error('Không kết nối');return {xuat_hddt:truong==='xong',loi:truong==='loi'?'Đã duyệt, đơn còn nháp. Kho thiếu 3 bánh.':''};},
      baoTin:async m=>bao.push(m),toast:m=>bao.push(m),errMsg:e=>e.message,
      go:()=>{},scrDuyetTang:()=>{},dtgChiTiet:{SI296:{}}});
    vm.runInContext(fs.readFileSync(path.join(bep,'41-duyet-don-tang.js'),'utf8'),c);
    await c.dtgBam({target:{closest:s=>s==='[data-dtgok]'?{getAttribute:()=> 'SI296'}:null}});
    assert.strictEqual(goi.length,truong==='huy'?0:1);
    if(truong==='loi')assert(bao.some(m=>m.includes('Kho thiếu 3 bánh')));
    if(truong==='xong')assert(bao.some(m=>m.includes('gửi phát hành')));
    if(truong==='api')assert(bao.some(m=>m.includes('Không kết nối')));
  }
  for (const loi of [false,true]) {
    const doc=require('./dom_gia.js').taiLieuGia(),goi=[],bao=[],di=[];
    doc.body.contains=e=>e.parentNode===doc.body;
    let nhip;
    const c=vm.createContext({document:doc,posQrLoi:()=>'<div>Chưa khai tài khoản</div>',posTaiKhoan:()=>({}),posTkCk:()=>({}),posQrUrl:()=>'',h:x=>String(x),money:x=>String(x),
      posBillVua:null,setInterval:fn=>{nhip=fn;return 1;},clearInterval:()=>{},busy:()=>{},
      toast:m=>bao.push(m),go:()=>di.push(1),scrPosDs:()=>{},scrPosQuay:()=>{},
      api:async m=>{goi.push(m);if(m.endsWith('pos_kiem_sepay'))return {du:1,nhan:100000};
        if(loi)throw Error('Giao dịch đã có chủ');return {ok:1};}});
    vm.runInContext(ham(fs.readFileSync(path.join(bep,'09-tinh-tien-quay.js'),'utf8'),'posQrSheet'),c);
    c.posQrSheet('VGB296',100000,'SI296','Tại chỗ','TCV');
    await nhip();
    const ov=doc.body.children[0],nut=ov.querySelector('[data-y]');
    assert(nut.textContent.includes('Lưu đơn'));
    await ov.onclick({target:nut});
    assert.deepStrictEqual(goi,['vagabond.ban_hang.pos_kiem_sepay','vagabond.ban_hang.pos_luu_don']);
    assert.strictEqual(di.length,loi?0:1);
    assert(bao.some(m=>m.includes(loi?'Giao dịch đã có chủ':'Đã lưu đơn nháp')));
  }
  for (const vai of ['Sales User','Accounts User','Accounts Manager','System Manager']) {
    const doc=require('./dom_gia.js').taiLieuGia();
    const c=vm.createContext({document:doc,hasRole:r=>r===vai,today:()=> '2026-09-13',h:String,money:String,
      api:async()=>({rows:[{name:'SI296',docstatus:0}]}),getList:async()=>[],
      chipNgay:()=>'',locNguonPt:()=>[],locHddt:()=>[],locTim:()=>({k:'tat_ca',loc:()=>true}),
      locHang:()=>'',locKhoiTong:()=>'',khachTrenDon:()=>({}),
      frame:(ten,html,opt)=>{doc.body.innerHTML=html+(opt?.footer||'');return doc.body;}});
    // v550: chip va chip loc trang thai kho nam o 49-tru-kho-bu.js.
    require('./loc_gon_that.js')(c);
    vm.runInContext(fs.readFileSync(path.join(bep,'49-tru-kho-bu.js'),'utf8'),c);
    vm.runInContext(fs.readFileSync(path.join(bep,'08-doanh-so-sales.js'),'utf8'),c);
    c.veODate=()=>{};c.timDonGan=()=>{};c.chipNgay=()=>'';c.dsChips=()=>'';
    await c.scrDoanhSo();
    assert.strictEqual(!!doc.body.querySelector('[data-ds="chot"]'),vai!=='Sales User');
  }
  console.log('14/14 ca xử lý Lưu đơn, QR, Duyệt, quyền ghi sổ và chip phương thức đạt');
})().catch(e=>{console.error(e);process.exit(1);});
