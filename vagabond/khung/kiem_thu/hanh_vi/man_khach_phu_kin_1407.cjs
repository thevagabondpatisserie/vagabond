/* v1407: màn phụ không cảm ứng tự phủ kín nhờ cú chạm của thu ngân; tải lại app thì màn khách nhường tab ngay.
 * Nạp NGUYÊN app_bep.js và NGUYÊN trang man-hinh-khach.html, nối bằng kênh giả và postMessage giả.
 * Cú chuyển quyền thật của Chrome: cong_cu/thu_man_khach_phu_kin.cjs. */
'use strict';
const assert = require('assert'), fs = require('fs'), path = require('path'), vm = require('vm');
const { run, g, tl } = require('./phan_quyen_a_1113.cjs');
const { taiLieuGia } = require('./dom_gia');
const TRANG = fs.readFileSync(path.join(__dirname, '../../../www/man-hinh-khach.html'), 'utf8').match(/<script>([\s\S]*?)<\/script>/)[1];
const GOC = 'https://app.invalid';
const cho = async () => { for (let i = 0; i < 6; i++) await new Promise(r => setImmediate(r)); };
const ben = new Set();
function Kenh() { ben.add(this); this.postMessage = m => [...ben].forEach(k => { if (k !== this && k.onmessage) k.onmessage({ data: JSON.parse(JSON.stringify(m)) }); }); }
const loiNhac = () => tl.getElementById('cfdChip').textContent;

exports.main = async function () {
  let gio = Date.now(), coCham = true;
  class Ngay extends Date { static now() { return gio; } }
  Object.assign(g, { BroadcastChannel: Kenh, Date: Ngay });
  Object.defineProperty(g.navigator, 'userActivation', { value: { get isActive() { return coCham; } } });
  run('api=async function(){return {ds:[]};};cfdGoiCuoi=null;cfdKenh();');
  const o = tl.createElement('div'); o.id = 'cfdChip'; tl.body.appendChild(o);
  o.closest = () => null; /* các bộ nghe cú bấm khác của app không liên quan ở đây */

  /* Trang khách, mở ra từ app; biến to giả lập việc đang phủ kín. */
  const khoTrang = {};
  const d = taiLieuGia(), nghe = {}, gui = []; let phong = 0, choPhong = true;
  for (const id of ['man', 'qc', 'nutTo']) { const x = d.createElement('div'); x.setAttribute('id', id); d.body.appendChild(x); }
  d.addEventListener = () => {}; d.fullscreenElement = null;
  d.documentElement = { requestFullscreen() { phong++; if (!choPhong) return Promise.reject(Error('chặn')); d.fullscreenElement = d.documentElement; return Promise.resolve(); } };
  const cua = { closed: false, postMessage(m, kieu) { gui.push(kieu); nghe.message({ data: m, origin: GOC }); } };
  const c = { document: d, console, navigator: {}, location: { search: '?phu=1', origin: GOC }, addEventListener: (k, f) => { nghe[k] = f; }, innerWidth: 1024, innerHeight: 768, BroadcastChannel: Kenh, Date: Ngay,
    localStorage: { getItem: () => null, setItem(k, v) { khoTrang[k] = v; } }, setTimeout: () => 0, setInterval: () => 0, clearInterval() {}, clearTimeout() {}, Image: function () {},
    opener: { closed: false, postMessage(m, dich) { assert.strictEqual(dich, GOC); g.tinGia = { data: m, origin: GOC, source: cua }; run('cfdNhanXinTo(window.tinGia)'); } } };
  c.window = c; vm.createContext(c); vm.runInContext(TRANG, c); c.kenhTrang = [...ben].slice(-1)[0];
  const man = () => d.getElementById('man').innerHTML;
  const day = ten => { g.tenMon = ten; run('cfdDay({mon:[{ten:window.tenMon,qty:1,rate:1000}],pt:"Tiền mặt"},{ten:"Quầy mẫu"},1000,"",false,"")'); };

  /* 1. Đang có bill, chưa phủ kín: nói đúng việc cần làm; cú chạm kế tiếp của thu ngân là phủ kín. */
  day('Bánh mẫu'); assert(man().includes('Bánh mẫu'));
  assert(/Bấm tiếp một lần ở màn này/.test(loiNhac()), loiNhac());
  coCham = false; assert.strictEqual(run('cfdChuyenCham()'), false, 'nút vừa dùng mất cú chạm thì chờ cú sau');
  coCham = true; tl.dispatchEvent({ type: 'click', target: o }); await cho();
  assert.strictEqual(phong, 1); assert.deepStrictEqual(JSON.parse(JSON.stringify(gui)), [{ targetOrigin: GOC, delegate: 'fullscreen' }]);
  assert(/Đang bật, khách nhìn thấy/.test(loiNhac()), loiNhac());

  /* 2. Đã phủ kín thì không tiêu thêm cú chạm nào của thu ngân. */
  day('Bánh mẫu 2'); for (let i = 0; i < 4; i++) tl.dispatchEvent({ type: 'click', target: o });
  assert.strictEqual(gui.length, 1);

  /* 3. Chrome không cho: thử ba lần rồi thôi, chỉ cách làm tay. Bấm Mở thì được thử lại. */
  d.fullscreenElement = null; choPhong = false; gui.length = 0;
  for (let i = 0; i < 6; i++) { day('Bánh ' + i); tl.dispatchEvent({ type: 'click', target: o }); await cho(); }
  assert.strictEqual(gui.length, 3); assert(/Đưa chuột sang màn khách bấm một lần/.test(loiNhac()), loiNhac());
  choPhong = true; await run('cfdMo()'); await cho(); assert.strictEqual(gui.length, 4); assert(d.fullscreenElement);

  /* 4. Tin từ trang khác tên miền, tin lạ: bỏ qua ở cả hai bên. */
  d.fullscreenElement = null; phong = 0;
  nghe.message({ data: { gt: 1, loai: 'phu_kin' }, origin: 'https://la.invalid' }); nghe.message({ data: null, origin: GOC }); nghe.message({ data: { gt: 1, loai: 'la' }, origin: GOC });
  assert.strictEqual(phong, 0);
  run('cfdXinToLuc=0;cfdNhanXinTo({data:{gt:1,loai:"xin_to"},origin:"https://la.invalid",source:{}})'); assert.strictEqual(run('cfdXinToLuc'), 0);

  /* 5. Tải lại app: tab cũ báo rời, bill cũ cất ngay, tab mới lên liền. Tab lạ báo rời thì không ảnh hưởng. */
  day('Món tab cũ'); const cu = run('cfdMaTab()');
  const kenh = new Kenh(); kenh.postMessage({ gt: 1, loai: 'roi', tab: 'KHAC' }); assert(man().includes('Món tab cũ'));
  kenh.postMessage({ gt: 1, loai: 'roi', tab: cu }); assert(!man().includes('Món tab cũ'));
  run('cfdTab=""'); day('Món tab mới'); assert(man().includes('Món tab mới'));

  /* 6. Hỏi quảng cáo theo đúng điểm bán; đổi điểm thì hỏi lại ngay, câu trả lời muộn của điểm cũ bị bỏ. */
  const hoiQc = []; g.hoiQc = a => { let t; const p = new Promise(r => { t = r; }); hoiQc.push([a.diem, t]); return p; };
  run('api=function(m,a){return window.hoiQc(a);};cfdQcGoi=null;cfdQcLuc=0;cfdQcDiem=""');
  const quay = ma => { g.maQ = ma; run('cfdDay({mon:[],pt:""},{ma:window.maQ,ten:"Q"},0,"",false,"")'); };
  quay('Q1'); quay('Q1'); quay('Q2'); assert.deepStrictEqual(hoiQc.map(x => x[0]), ['Q1', 'Q2']);
  hoiQc[1][1]({ ds: [{ ten: 'của Q2' }] }); await cho(); hoiQc[0][1]({ ds: [{ ten: 'của Q1' }] }); await cho();
  assert.strictEqual(run('cfdQcGoi.ds[0].ten'), 'của Q2');
  gio += 301000; quay('Q2'); assert.strictEqual(hoiQc.length, 3, 'năm phút hỏi lại một lần');

  /* 7. Codex PR 1503: hai tab tính tiền ở hai điểm. Quảng cáo đi theo đúng tab màn khách đang bám, kể cả khi
     quảng cáo của tab kia tới trước, và đổi theo lúc chuyển tab. */
  ben.forEach(k => { if (k !== c.kenhTrang) ben.delete(k); });
  const phat = m => c.kenhTrang.onmessage({ data: Object.assign({ gt: 1, luc: gio }, m) });
  const qc = (tab, ten) => phat({ loai: 'quang_cao', tab, ds: [{ ten, anh: '/files/' + tab + '.jpg', gia: 1000 }] });
  const tt = tab => phat({ loai: 'trang_thai', tab, man: 'chao', mon: [], quay: tab });
  const dang = () => JSON.parse(Object.values(khoTrang)[0]).ds.map(x => x.ten).join();
  phat({ loai: 'roi', tab: run('cfdMaTab()') });
  qc('A', 'Món quầy A'); qc('B', 'Món quầy B'); tt('A'); assert.strictEqual(dang(), 'Món quầy A');
  qc('B', 'Món quầy B mới'); tt('B'); assert.strictEqual(dang(), 'Món quầy A', 'tab không được bám không đổi được quảng cáo');
  phat({ loai: 'roi', tab: 'A' }); tt('B'); assert.strictEqual(dang(), 'Món quầy B mới');

  /* 8. PR 1506: đổi sang quầy khác mà danh sách quầy đó chưa tới. Món, giá quầy cũ gỡ NGAY, cả bản nhớ trên máy
     (tải lại trang không hiện lại); bánh mùa vẫn chạy. Danh sách tới muộn của quầy cũ không lọt vào. */
  const ds = ten => [{ loai: 'mua', ten: 'Hộp mùa', anh: '/files/mua.jpg' }, { loai: 'moi', ten: ten + ' mới', anh: '/files/' + ten + '1.jpg', gia: 1 }, { loai: 'banh', ten: ten + ' còn', anh: '/files/' + ten + '2.jpg', gia: 1 }];
  const goiQc = (tab, diem) => phat({ loai: 'quang_cao', tab, ma_quay: diem, ds: ds(diem) });
  const st = (tab, diem) => phat({ loai: 'trang_thai', tab, ma_quay: diem, man: 'chao', mon: [], quay: diem });
  phat({ loai: 'roi', tab: 'B' });
  st('C', 'QC'); goiQc('C', 'QC'); assert.strictEqual(dang(), 'Hộp mùa,QC mới,QC còn');
  st('C', 'QC'); assert.strictEqual(dang(), 'Hộp mùa,QC mới,QC còn', 'nhịp cùng điểm không gỡ gì');
  phat({ loai: 'roi', tab: 'C' }); st('D', 'QD'); assert.strictEqual(dang(), 'Hộp mùa', 'tab khác, điểm khác');
  assert.strictEqual(JSON.parse(Object.values(khoTrang)[0]).diem, 'QD');
  goiQc('D', 'QD'); assert.strictEqual(dang(), 'Hộp mùa,QD mới,QD còn');
  st('D', 'QE'); assert.strictEqual(dang(), 'Hộp mùa', 'cùng tab đổi điểm');
  goiQc('D', 'QD'); assert.strictEqual(dang(), 'Hộp mùa', 'danh sách điểm cũ tới muộn'); st('D', 'QE'); assert.strictEqual(dang(), 'Hộp mùa');
  goiQc('D', 'QE'); assert.strictEqual(dang(), 'Hộp mùa,QE mới,QE còn');
  phat({ loai: 'roi', tab: 'D' }); st('E', 'QE'); assert.strictEqual(dang(), 'Hộp mùa,QE mới,QE còn', 'tải lại app cùng điểm thì giữ');
  /* App: đổi điểm mà máy chủ lỗi thì không phát lại gói của điểm cũ cho trang mới mở. */
  quay('Q3'); hoiQc[hoiQc.length - 1][1](null); await cho(); assert.strictEqual(run('cfdQcGoi'), null); assert.strictEqual(run('cfdGoiCuoi.ma_quay'), 'Q3');
  assert.deepStrictEqual(JSON.parse(run('JSON.stringify([cfdGoiCamOn({ma:"Q3"},1000,"T",1,25)].map(function(x){return [x.ma_quay,x.diem];})[0])')), ['Q3', 25]);

  /* 9. Codex PR 1503: trang ĐANG HIỆN của quầy cũ cũng phải gỡ ngay, kể cả khi hình thay thế chưa tải xong. */
  const hinh = []; c.Image = function () { hinh.push(this); };
  const tai = ten => { const x = hinh.filter(y => String(y.src).includes(ten)); assert(x.length, 'có tải ' + ten); x[x.length - 1].onload(); };
  const qcMan = () => d.getElementById('qc').innerHTML, che = () => d.body.getAttribute('data-che');
  const ban = (tab, q, loai) => phat({ loai: 'quang_cao', tab, ma_quay: q, ds: [{ loai: 'banh', ten: 'Món ' + q, anh: '/files/' + q + '.jpg', gia: 123000 }].concat(loai ? [{ loai: 'mua', ten: 'Hộp chung', anh: '/files/chung.jpg' }] : []) });
  phat({ loai: 'roi', tab: 'E' });
  ban('F', 'QF', 1); st('F', 'QF'); tai('QF.jpg'); assert(qcMan().includes('Món QF') && qcMan().includes('123.000')); assert.strictEqual(che(), 'ranh');
  st('F', 'QG'); assert(!qcMan().includes('QF') && !qcMan().includes('123.000'), 'gỡ ngay, hình thay chưa tải xong'); assert.strictEqual(che(), 'loi', 'trong lúc chờ thì hiện lời chào, không để khung trống');
  tai('chung.jpg'); assert(qcMan().includes('Hộp chung')); assert.strictEqual(che(), 'ranh');
  /* Hình của quầy cũ đang tải dở lúc đổi: tải xong muộn cũng không hiện; danh sách quầy mới đã cất sẵn thì dùng ngay. */
  ban('F', 'QG'); const muon = hinh[hinh.length - 1]; assert(muon.src.includes('QG.jpg'));
  ban('H', 'QH'); phat({ loai: 'roi', tab: 'F' }); st('H', 'QH'); muon.onload(); assert(!qcMan().includes('Món QG'));
  tai('QH.jpg'); assert(qcMan().includes('Món QH'));
  console.log('man_khach_phu_kin_1407: đạt');
};
