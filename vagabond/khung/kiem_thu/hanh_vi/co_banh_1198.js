/* Ca kiểm HÀNH VI v1198: nút In cờ ở màn Đơn hàng. Nạp cả màn như mot_man_don_hang_1090.js, bấm nút bằng
 * sự kiện click thật, đọc trang A4 gửi ra máy in. Dữ liệu giả.
 * Chạy: node vagabond/khung/kiem_thu/hanh_vi/co_banh_1198.js */
'use strict';
const assert = require('assert/strict');
const { napApp, don, nghi } = require('./mot_man_don_hang_1090.js');
const thuong = x => JSON.parse(JSON.stringify(x));
const MAU = [['do', 'Đỏ', '#d9213c', '#ffffff'], ['vang', 'Vàng', '#f2b01e', '#1c1a17'], ['tim', 'Tím', '#7d1db5', '#ffffff']].map(m => ({ k: m[0], ten: m[1], nen: m[2], chu: m[3] }));
const co = (ten, chu, mau, tu) => ({ ten, co: '12cm', khoa: ten.toLowerCase(), anh: '', chu, so: chu ? 1 : 0, mau, tu: tu || 'quy_luat', mau_banh: '' });

function app(vai) {
  const a = napApp(vai || ['Sales User']);
  a.ds = [don('A1', 'gan', {}, { loi_chuc: 'Mừng bé', gio: '15h - 17h' }), don('A2', 'gan', {}, { loi_chuc: '18h', gio: '9h - 11h' }), don('A3', 'gan', null, { loi_chuc: 'Mừng mẹ' }),
    don('A4', 'gan', {}), don('F1', 'xong', {}, { loi_chuc: 'Đã giao rồi' }), don('G1', 'huy', {}, { loi_chuc: 'Đã huỷ' }), don('S1', 'gan', {}, { khoa: 'si:S1', nguon: 'si', loi_chuc: 'Sỉ' })];
  a.dap['co_banh.lay'] = { mau: MAU, don: [
    { vd: 'VD-A2', ma: 'A2', khach: 'Khách A2', ngay: '2026-11-20', gio: '9h - 11h', ghi: '18h', co: [co('Obon', '', 'do', 'chua')] },
    { vd: 'VD-A1', ma: 'A1', khach: 'Khách A1', ngay: '2026-11-20', gio: '15h - 17h', ghi: 'Mừng bé <b>', co: [co('Epi', 'Happy Birthday <b>Bé</b> ❤️', 'vang'), co('Obon', 'Mừng thọ', 'do', 'chua')] }] };
  a.g.location.origin = 'https://app.vi-du.test';
  a.g.anhNhoTai = async () => {}; a.g.anhNhoThe = u => '<img src="' + u + '">';
  const nho = {}; a.g.localStorage = { getItem: k => (k in nho ? nho[k] : null), setItem: (k, v) => { nho[k] = String(v); }, removeItem: k => { delete nho[k]; } };
  a.in = [];
  a.g.open = () => ({ document: { open() {}, close() {}, write(x) { a.in.push(x); } } });
  a.q = s => a.tl.querySelector(s);
  a.go = async (ma, chu) => { const o = a.q('[data-cochu="' + ma + '"]'); o.value = chu; o.dispatchEvent({ type: 'input', target: o, bubbles: true }); await nghi(); };
  return a;
}

(async function () {
  let a = app();
  await a.mo();
  const nut = a.q('[data-sddinco]');
  assert(/In cờ · 3 đơn/.test(nut.textContent), 'đếm đơn còn phải làm có ghi chú, bỏ đã giao, đã huỷ, sỉ: ' + nut.textContent);
  await a.bam(nut);
  const lay = a.goi.filter(x => x[0] === 'co_banh.lay');
  assert.deepEqual(JSON.parse(lay[0][1].names), ['VD-A2', 'VD-A1'], 'gửi đúng vận đơn, theo giờ nhận');
  assert.equal(a.dinh(), 'scrInCo');
  const chu = a.q('#vgbBody').textContent;
  assert(/1 đơn chưa lên cờ/.test(chu), 'đơn chưa có vận đơn phải báo, không im lặng');
  await a.bam(a.q('[data-coxemthieu]')); assert(/A3\. Ở màn Đơn hàng Madeleine/.test(a.q('[data-cothieu]').textContent));
  assert(chu.indexOf('Khách A1') < chu.indexOf('Khách A2'), 'đơn không thấy lời chúc xuống cuối');
  assert.equal(a.q('#coIn').textContent, 'In 2 cờ · 1 trang A4');

  /* Bớt, thêm, bỏ hết, chọn hết. Khoá 0_x là đơn A1, 1_0 là A2. */
  await a.bam(a.q('[data-cothem="0_0"]')); assert.equal(a.q('#coIn').textContent, 'In 3 cờ · 1 trang A4');
  await a.bam(a.q('[data-cotatca="0"]')); assert.equal(a.q('#coIn').textContent, 'Chưa có cờ để in');
  await a.bam(a.q('#coIn')); assert.equal(a.in.length, 0, 'không có cờ thì không mở trang in');
  await a.bam(a.q('[data-cotatca="1"]')); assert.equal(a.q('#coIn').textContent, 'In 2 cờ · 1 trang A4');

  /* Gõ chữ cho bánh chưa có lời chúc: ô đang gõ giữ nguyên, tự thành một lá cờ. */
  await a.bam(a.q('[data-como="1_0"]'));
  const o = a.q('[data-cochu="1_0"]');
  await a.go('1_0', 'mừng tân gia');
  assert(a.q('[data-cochu="1_0"]') === o, 'ô đang gõ không bị thay');
  assert.equal(a.q('#coIn').textContent, 'In 3 cờ · 1 trang A4');

  /* Đổi màu rồi nhớ cho bánh đó: mọi lá cờ cùng bánh đổi theo, gửi đúng tên và màu. */
  await a.bam(a.tl.querySelectorAll('[data-comau="1_0"]').filter(x => x.getAttribute('data-k') === 'tim')[0]);
  await a.bam(a.q('[data-conho="1_0"]'));
  assert.deepEqual(thuong(a.goi.filter(x => x[0] === 'co_banh.nho_mau')), [['co_banh.nho_mau', { banh: 'Obon', mau: 'tim' }]]);
  await a.bam(a.tl.querySelectorAll('[data-cohoa="1_0"]').filter(x => x.getAttribute('data-k') === '1')[0]);

  await a.bam(a.q('#coIn'));
  assert.equal(a.in.length, 1);
  const t = a.in[0], trang = t.split('<svg class="t"').slice(1);
  assert.equal(trang.length, 1);
  assert(/@page\{size:A4 portrait;margin:0\}/.test(t) && /print-color-adjust:exact/.test(t), 'A4, giữ màu nền');
  assert.equal((t.match(/fill="#7d1db5"/g) || []).length, 2, 'hai lá Obon cùng đổi màu tím, mỗi lá một mảnh liền');
  assert.equal((t.match(/fill="#f2b01e"/g) || []).length, 1);
  assert(/MỪNG THỌ/.test(t) && /mừng tân gia/.test(t), 'viết hoa hết là mặc định, giữ nguyên chữ thì giữ');
  assert(t.indexOf('<b>') < 0 && t.indexOf('<B>') < 0, 'chữ của khách không thành thẻ HTML');
  assert(t.indexOf('🖤') > 0 && t.indexOf('❤') < 0, 'tim đen trên cờ vàng chữ đen');
  assert(/<text font-size="[\d.]+" fill="#1c1a17" stroke="#1c1a17" stroke-width="0\.\d+"/.test(t), 'nét chữ dày thêm, cùng màu chữ');
  assert(/A1 · 15h - 17h · Epi 12cm/.test(t), 'chân cờ ghi của đơn nào');

  /* Trình duyệt chặn cửa sổ thì phải nói. */
  a.g.open = () => null; await a.bam(a.q('#coIn'));
  assert(/chặn cửa sổ in/.test(a.toast.pop()));

  /* Bản đo: cờ nằm trọn trong A4, hai lá liền nhau không chồng lên nhau, chữ không tràn thân cờ. */
  const g = a.g;
  assert(g.CO_CO.length <= 8, 'quá 8 cỡ thì phải mở sheet có ô tìm (2b.2)');
  g.CO_CO.map(r => ({ r, k: String(r) })).forEach(c => {
    const k = g.coKhuon(c.r);
    assert(g.coXep(Array(4).fill(c.r)).trang.length === 1, c.k + ' một trang không đủ 4 lá');
    assert(k.nhip - k.b >= 4, c.k + ' chữ nhỏ dưới cờ đè lên lá kế');
    ['A', 'Happy Birthday', 'Chúc mừng sinh nhật bé Bắp 5 tuổi', 'Rất dài '.repeat(30).trim(), 'dòng một\ndòng hai\ndòng ba'].forEach(s => {
      const v = g.coVua(g.coChu({ chu: s }, false), k, g.coDoRong), n = v.ds.length;
      assert(n * 0.95 * v.c <= k.b * 0.85, 'cao quá thân cờ');
      v.ds.forEach(d => assert(g.coDoRong(d) * v.c <= 0.58 * c.r + 0.01, 'chữ lấn vào phần để bẻ: ' + d));
    });
  });
  /* Theo mẫu anh gửi: một mảnh liền, một màu, không bóng, không dấu gấp, hai đầu khoét đuôi én, rộng đúng cỡ đã chọn. Màn xem và tờ in cùng một hình. */
  const diem = r => { const k = g.coKhuon(r), y = x => -Math.sqrt(k.ro * k.ro - x * x), t = [], d = []; for (let j = 0; j <= 120; j++) { const x = -r / 2 + r * j / 120; t.push([x, y(x)]); d.push([x, y(x) + k.b]); } return t.concat(d); };
  g.CO_CO.map(r => ({ r, k: String(r) })).forEach(c => {
    const nen = { nen: '#e60046', chu: '#ffffff' }, hinh = g.coVe({ chu: 'Anna' }, c.r, nen, 'a').g, vien = /data-cola="1" fill="#e60046" d="([^"]+)"/.exec(hinh)[1];
    assert.deepEqual([...new Set(hinh.match(/fill="#[0-9a-f]{6}"/g))].sort(), ['fill="#e60046"', 'fill="#ffffff"'], 'còn mảng bóng'); assert(!/dasharray/.test(hinh), 'còn nét gấp');
    assert.equal(hinh.split('data-cola').length - 1, 1); assert.equal((vien.match(/M/g) || []).length, 1, 'phải một mảnh liền'); assert.equal((vien.match(/L/g) || []).length, 3, 'khoét hai đầu');
    const so = vien.replace(/A[\d.]+ [\d.]+ 0 0 [01] /g, 'L').match(/-?[\d.]+ -?[\d.]+/g).map(x => x.split(' ').map(Number)), xs = so.map(x => x[0]);
    assert(Math.abs(Math.max(...xs) - Math.min(...xs) - c.r) < 0.02, 'không đúng cỡ ' + c.r);
    assert(Math.abs(so[2][0] - 0.4 * c.r) < 0.02 && so[2][1] > so[1][1] && so[2][1] < so[3][1], 'chỗ khoét sai: ' + so[2]);
  });
  /* Xếp trang: mọi cách trộn cỡ đều đủ lá, trong lề, không lá nào đè lá nào (đo bằng các điểm trên viền hai lá). */
  const trong = (r, x, y) => { const k = g.coKhuon(r), t = Math.abs(x) < r / 2 ? y + Math.sqrt(k.ro * k.ro - x * x) : -1; return t > 0.01 && t < k.b - 0.01; };
  [Array(9).fill(152), Array(30).fill(98), [200, 98, 152, 98, 180, 130, 152, 98, 98, 98, 200], [98, 200], [180, 180, 180, 98], [130, 98, 98, 98, 130, 98]].forEach(rs => {
    const x = g.coXep(rs), co = [].concat(...x.trang);
    assert.deepEqual(thuong(co.map(p => p.i)).sort((m, n) => m - n), rs.map((_, i) => i), 'đủ lá, không trùng');
    x.trang.forEach(tr => tr.forEach(p => {
      const v = diem(rs[p.i]);
      v.forEach(q => assert(p.x + q[0] >= 5.9 && p.x + q[0] <= x.R - 5.9 && p.y + q[1] >= 5.9 && p.y + q[1] <= x.C - 5.9, 'ra ngoài lề: ' + rs));
      tr.forEach(o => { if (o !== p) v.forEach(q => assert(!trong(rs[o.i], p.x + q[0] - o.x, p.y + q[1] - o.y), 'hai lá đè nhau: ' + rs)); });
    }));
  });
  assert(g.coXep(Array(5).fill(152)).trang.length === 1 && g.coXep(Array(5).fill(130)).trang.length === 1);
  assert.deepEqual(thuong(g.coChia('HAPPY BIRTHDAY MY SWEETHEART', 2, x => x.length)), ['HAPPY BIRTHDAY', 'MY SWEETHEART']);
  assert.deepEqual(thuong(g.coChia('CHÚC MỪNG NGÀY CƯỚI BỐ MẸ, CẢ NHÀ YÊU BỐ MẸ NHIỀU', 2, x => x.length)), ['CHÚC MỪNG NGÀY CƯỚI BỐ MẸ,', 'CẢ NHÀ YÊU BỐ MẸ NHIỀU'], 'không cắt đôi từ ghép');
  assert.deepEqual(thuong(g.coChu({ chu: ' Mẹ  yêu \n\n 25/12 ' }, false)), ['MẸ YÊU', '25/12']);

  /* Nhiều đơn chưa có vận đơn: một dòng đếm số, bấm mới ra mã đơn. */
  a = app(); for (let i = 0; i < 12; i++) a.ds.push(don('T' + i, 'gan', null, { loi_chuc: 'Mừng' })); await a.mo(); await a.bam(a.q('[data-sddinco]'));
  const bao = () => a.q('[data-cothieu]').textContent;
assert(/13 đơn chưa lên cờ/.test(bao()) && !/A3|T\d/.test(bao()), 'chỉ một dòng đếm số: ' + bao());
  await a.bam(a.q('[data-coxemthieu]')); assert.equal((bao().match(/A3|T\d+/g) || []).length, 13);

  /* Ghi chú dài thu còn hai dòng, bấm mới mở; ghi chú ngắn thì không có nút. */
  a = app(); a.dap['co_banh.lay'].don[0].ghi = 'Ghi chú dài '.repeat(20); await a.mo(); await a.bam(a.q('[data-sddinco]'));
  assert.equal(a.tl.querySelectorAll('[data-comoghi]').length, 1);
  await a.bam(a.q('[data-comoghi]')); assert.equal(a.tl.querySelectorAll('[data-comoghi]').length, 0);

  /* Nút trên bảng xem một đơn. */
  a = app(); await a.mo(); await a.bam(a.the('A1'));
  await a.bam(a.tl.querySelectorAll('[data-sddco1]').pop());
  assert.deepEqual(JSON.parse(a.goi.filter(x => x[0] === 'co_banh.lay')[0][1].names), ['VD-A1']);
  /* Không đơn nào có ghi chú thì không có nút. */
  a = app(); a.ds.forEach(r => { r.loi_chuc = ''; }); await a.mo(); assert(!a.q('[data-sddinco]'));
  /* Tạo cờ nhanh: không cần đơn nào, gõ xong ra cờ; bấm tiếp trong màn In cờ thì nối thêm, giữ cờ cũ. */
  const nhanh = async chu => { await a.bam(a.q('[data-conhanh]')); await a.bam(a.tl.querySelectorAll('[data-cntab]').filter(x => x.getAttribute('data-cntab') === 'dan').pop()); const o = a.tl.getElementById('coNhanhChu'); o.value = chu; await a.bam(a.tl.getElementById('coNhanhOk')); };
  const BANH = [['Very Cherry', 'do'], ['Epi', 'vang'], ['Obon', 'tim'], ['Bánh Bốn', 'do'], ['Bánh Năm', 'do'], ['Bánh Sáu', 'do'], ['Đậu Đỏ', 'tim']].map(x => ({ ten: x[0], khoa: x[0].toLowerCase(), anh: '', mau: x[1], tu: 'quy_luat' }));
  a.dap['co_banh.chon_banh'] = { banh: BANH, mau: MAU };
  a.dap['co_banh.tao_nhanh'] = { mau: MAU, bo: 1, co: [co('Very Cherry', 'Mừng Mẫu', 'do'), Object.assign(co('', 'Mừng bé', 'do', 'chua'), { co: '', khoa: '' })] };
  await nhanh(''); assert.equal(a.goi.filter(x => x[0] === 'co_banh.tao_nhanh').length, 0, 'trống thì không gọi máy chủ');
  a.tl.querySelectorAll('.sh').forEach(x => x.remove());
  await nhanh('Very Cherry: Mừng Mẫu\nMừng bé');
  assert.equal(a.dinh(), 'scrInCo'); assert.equal(a.q('#coIn').textContent, 'In 2 cờ · 1 trang A4'); assert(/bỏ 1 dòng/.test(a.toast.pop()));
  await nhanh('thêm'); assert.equal(a.q('#coIn').textContent, 'In 4 cờ · 1 trang A4'); assert.equal(a.dinh(), 'scrInCo');
  await a.bam(a.q('#coIn')); assert.equal((a.in[0].match(/MỪNG MẪU/g) || []).length, 2);

  /* v1214: Tạo cờ nhanh bằng nút: chọn bánh ra màu, đổi màu, số cờ, câu mẫu; ô đang gõ không bị thay; không gọi máy chủ để tạo cờ. */
  a = app(); a.dap['co_banh.chon_banh'] = { banh: BANH, mau: MAU }; await a.mo(); await a.bam(a.q('[data-conhanh]'));
  const cn = k => a.q('[data-cn="' + k + '"]'), go1 = async (id, chu) => { const e = a.q('#' + id); e.value = chu; e.dispatchEvent({ type: 'input', target: e, bubbles: true }); await nghi(); }, mauCn = k => a.tl.querySelectorAll('[data-cnmau]').filter(x => x.getAttribute('data-k') === k)[0];
  assert(!/Đậu Đỏ/.test(cn('luoi').textContent), 'chưa tìm thì chỉ hiện sáu bánh hay đặt');
  assert.equal(a.q('[data-cnxong]').textContent, 'Xem và in');
  await a.bam(a.q('[data-cnxong]')); assert.notEqual(a.dinh(), 'scrInCo', 'chưa có chữ thì chưa in được');
  const oChu = a.q('#cnChu');
  await go1('cnChu', 'Anna'); await a.bam(a.q('[data-cncau="0"]')); assert.equal(a.q('#cnChu').value, 'Happy Birthday Anna');
  await a.bam(a.q('[data-cncau="1"]')); assert.equal(a.q('#cnChu').value, 'Chúc mừng sinh nhật Anna', 'đổi câu mẫu vẫn giữ tên');
  await go1('cnTim', 'dau do'); assert(/Đậu Đỏ/.test(cn('luoi').textContent) && !/Epi/.test(cn('luoi').textContent));
  await a.bam(a.q('[data-cnbanh="đậu đỏ"]')); assert.equal(mauCn('tim').getAttribute('aria-pressed'), 'true');
  assert(cn('hinh').innerHTML.indexOf('#7d1db5') > 0 && /NHẬT ANNA|ANNA/.test(cn('hinh').textContent), 'lá cờ xem trước đúng màu, đúng chữ');
  assert(a.q('#cnChu') === oChu, 'ô đang gõ không bị thay');
  await a.bam(mauCn('vang')); await a.bam(a.q('[data-cnso="1"]')); await a.bam(a.tl.querySelectorAll('[data-cnhoa]').filter(x => x.getAttribute('data-k') === '1')[0]);
  assert(/Xem và in 2 cờ/.test(cn('cuoi').textContent));
  const coCn = k => a.tl.querySelectorAll('[data-cnco]').filter(x => x.getAttribute('data-k') === k)[0];
  assert.equal(coCn('190').getAttribute('aria-pressed'), 'true'); await a.bam(coCn('200')); assert.equal(coCn('200').getAttribute('aria-pressed'), 'true');
  await a.bam(a.q('[data-cnthem]')); assert.equal(coCn('190').getAttribute('aria-pressed'), 'true', 'lá sau về cỡ chung'); assert.equal(a.q('#cnChu').value, ''); assert(/Anna x2/.test(cn('daco').textContent));
  await go1('cnChu', 'Bỏ đi'); await a.bam(a.q('[data-cnthem]')); await a.bam(a.q('[data-cnbo="1"]'));
  await go1('cnChu', 'Mừng thọ'); await a.bam(a.q('[data-cnxong]'));
  assert.equal(a.dinh(), 'scrInCo'); assert.equal(a.q('#coIn').textContent, 'In 3 cờ · 1 trang A4'); assert.equal(a.goi.filter(x => x[0] === 'co_banh.tao_nhanh').length, 0);
  /* Cỡ từng lá: hiện số cm, đổi cỡ chung không đụng lá đã chọn cỡ riêng, chọn trùng cỡ chung thì lại đi theo. */
  const cm = () => thuong(a.tl.querySelectorAll('[data-cocm]').map(x => x.textContent)), nutCo = (t, k) => a.tl.querySelectorAll('[' + t + ']').filter(x => x.getAttribute('data-k') === k)[0];
  assert.deepEqual(cm(), ['Cờ 20 cm, cỡ riêng', 'Cờ 19 cm']);
  await a.bam(a.q('[data-comoco]')); await a.bam(nutCo('data-coco', '160')); assert.deepEqual(cm(), ['Cờ 20 cm, cỡ riêng', 'Cờ 16 cm']);
  await a.bam(a.q('[data-como="0_0"]')); await a.bam(nutCo('data-cocola="0_0"', '160')); assert.deepEqual(cm(), ['Cờ 16 cm', 'Cờ 16 cm']);
  await a.bam(nutCo('data-cocola="0_0"', '180')); await a.bam(nutCo('data-coco', '150')); assert.deepEqual(cm(), ['Cờ 18 cm, cỡ riêng', 'Cờ 15 cm']);
  await a.bam(a.q('#coIn')); assert.equal((a.in[0].match(/Anna/g) || []).length, 2, 'giữ nguyên chữ thường'); assert(/MỪNG THỌ/.test(a.in[0]), 'cờ sau trở lại viết hoa');
  { const k = [180, 180, 150].map(r => g.coKhuon(r).ro.toFixed(2)); assert(k.every(r => a.in[0].indexOf('A' + (+r) + ' ' + (+r)) > 0), 'trang in vẽ đúng cỡ từng lá'); }
  assert.equal(a.goi.filter(x => x[0] === 'co_banh.da_in').length, 0, 'cờ không thuộc đơn nào thì không ghi');

  /* v1228: cờ theo cỡ bánh: 16, 18, 20 cm ra 19 cm, 12 cm ra 12 cm; cỡ chung chỉ cho lượt in đó, bấm Theo cỡ bánh thì về lại. */
  a = app(); a.dap['co_banh.lay'].don = [{ vd: 'VD-A1', ma: 'A1', khach: 'K', ngay: '2026-11-20', gio: '', ghi: '', co: ['12cm', '16cm', '18cm', '20cm', ''].map(x => Object.assign(co('Epi', 'Mừng', 'do'), { co: x })) }];
  a.g.localStorage.setItem('vgb_co_co', 'chuan');
  await a.mo(); await a.bam(a.q('[data-sddinco]'));
  const theo = ['Cờ 12 cm', 'Cờ 19 cm', 'Cờ 19 cm', 'Cờ 19 cm', 'Cờ 19 cm'], cm2 = () => thuong(a.tl.querySelectorAll('[data-cocm]').map(x => x.textContent));
  assert.deepEqual(cm2(), theo, 'cỡ đã nhớ ở bản cũ không được đè lên cỡ theo bánh'); assert(!nutCo('data-coco', '220'), 'chưa bấm thì chưa bày hết cỡ');
  await a.bam(a.q('[data-comoco]')); await a.bam(nutCo('data-coco', '220')); assert.deepEqual(cm2(), Array(5).fill('Cờ 22 cm'));
  await a.bam(a.q('[data-coco="0"]')); assert.deepEqual(cm2(), theo);
  await a.bam(a.q('[data-como="0_0"]')); await a.bam(nutCo('data-cocola="0_0"', '180')); assert.equal(cm2()[0], 'Cờ 18 cm, cỡ riêng');
  await a.bam(a.q('#coIn')); [180, 190].forEach(r => { const k = +g.coKhuon(r).ro.toFixed(2); assert(a.in[0].indexOf('A' + k + ' ' + k) > 0, 'trang in thiếu cỡ ' + r); });

  /* v1214: chip Chưa in cờ, Đã in cờ; nút In cờ chỉ lấy phần còn thiếu; in xong thì ghi. */
  const co4 = async () => {
    const x = app(); x.dap['co_banh.da_in'] = { so: 1 };
    x.ds[0].co_in = 'doi'; Object.assign(x.ds[1], { co_in: 'roi', co_in_luc: '2026-11-20 08:05', co_in_ten: 'Người Bán', co_dau: 'd2' }); x.ds[2].co_in = 'chua'; Object.assign(x.ds[4], { co_in: 'roi' });
    await x.mo(); return x;
  };
  const thay = x => x.tl.querySelectorAll('[data-sddthe]').map(o => o.getAttribute('data-sddthe').split(':')[1]).sort();
  a = await co4();
  const chip = (x, k) => x.q('[data-sddco="' + k + '"]');
  assert(/Chưa in cờ 2$/.test(chip(a, 'chua').textContent.trim()) && /Đã in cờ 2$/.test(chip(a, 'roi').textContent.trim()), chip(a, 'chua').textContent + chip(a, 'roi').textContent);
  assert(/In cờ · 2 đơn/.test(a.q('[data-sddinco]').textContent), a.q('[data-sddinco]').textContent);
  assert(/Đổi lời chúc, in lại cờ/.test(a.the('A1').textContent) && /Đã in cờ/.test(a.the('A2').textContent) && !a.the('A4').querySelector('[data-sddcotrang]'));
  await a.bam(chip(a, 'chua')); assert.deepEqual(thay(a), ['A1', 'A3']); assert.equal(chip(a, 'chua').getAttribute('aria-pressed'), 'true');
  assert(/Đã in cờ 2$/.test(chip(a, 'roi').textContent.trim()), 'đang lọc thì chip kia vẫn giữ số');
  await a.bam(chip(a, 'roi')); assert.deepEqual(thay(a), ['A2', 'F1']); assert(/In lại cờ · 1 đơn/.test(a.q('[data-sddinco]').textContent));
  await a.bam(chip(a, 'roi')); assert(thay(a).length > 4, 'bấm lại là bỏ lọc');
  a.dap['co_banh.lay'].don[1].dau = 'd1';
  await a.bam(a.q('[data-sddinco]'));
  assert.deepEqual(JSON.parse(a.goi.filter(x => x[0] === 'co_banh.lay')[0][1].names), ['VD-A1'], 'đơn đã in không vào lượt in này');
  const ghi = x => x.goi.filter(y => y[0] === 'co_banh.da_in').map(y => [JSON.parse(y[1].don), y[1].bo || 0]);
  assert.equal(ghi(a).length, 0, 'mới xem thì chưa ghi');
  await a.bam(a.q('#coIn'));
  assert.deepEqual(thuong(ghi(a)), [[[{ vd: 'VD-A1', dau: 'd1' }], 0]], 'chỉ đơn có lá cờ được in, kèm dấu lúc đọc');
  assert(/Đã ghi 1 đơn/.test(a.toast.pop()));
  a.dap['co_banh.da_in'] = null; a.g.open = () => null; await a.bam(a.q('#coIn')); assert.equal(ghi(a).length, 1, 'cửa sổ in bị chặn thì không ghi');

  /* In thiếu một lá thì đơn vẫn là chưa in; in nốt lá còn lại mới ghi. Bớt số lá hay xoá chữ cũng là thiếu (Codex #1236). */
  for (const bot of [async x => { await x.bam(x.q('[data-cobot="0_1"]')); }, async x => { await x.bam(x.q('[data-como="0_1"]')); await x.go('0_1', ''); }]) {
    a = await co4(); a.dap['co_banh.lay'].don[1].dau = 'd1'; await a.bam(a.q('[data-sddinco]')); await bot(a);
    await a.bam(a.q('#coIn')); assert.equal(a.in.length, 1); assert.equal(ghi(a).length, 0, 'mới in một trong hai lá'); assert(/1 đơn chưa in đủ cờ/.test(a.toast.pop()));
    if (a.q('[data-cochu="0_1"]')) await a.go('0_1', 'Mừng thọ'); else await a.bam(a.q('[data-cothem="0_1"]'));
    await a.bam(a.q('[data-cobot="0_0"]')); await a.bam(a.q('#coIn')); assert.equal(ghi(a).length, 1, 'in nốt lá kia thì đủ');
  }
  a = await co4(); a.dap['co_banh.lay'].don[1].co[0].so = 2; await a.bam(a.q('[data-sddinco]')); await a.bam(a.q('[data-cobot="0_0"]')); await a.bam(a.q('#coIn')); assert.equal(ghi(a).length, 0, 'cần hai lá giống nhau, mới in một');
  await a.bam(a.q('[data-cobot="0_1"]')); await a.bam(a.q('#coIn')); assert.equal(ghi(a).length, 1);

  /* Đánh dấu tay trên đơn: hai chiều, gửi dấu của chữ đang thấy. */
  a = await co4(); await a.bam(a.the('A2'));
  assert(/In lúc 8h05 20\/11, Người Bán/.test(a.tl.querySelectorAll('[data-sddcoai]').pop().textContent), a.tl.querySelectorAll('[data-sddcoai]').pop().textContent);
  await a.bam(a.tl.querySelectorAll('[data-sddcodau]').pop());
  assert.deepEqual(thuong(ghi(a)), [[[{ vd: 'VD-A2', dau: 'd2' }], 1]]);
  a = await co4(); await a.bam(a.the('A1')); await a.bam(a.tl.querySelectorAll('[data-sddcodau]').pop()); assert.equal(ghi(a)[0][1], 0);

  /* Quá 60 đơn: đọc nối tiếp từng phần, không báo lỗi, không sót. */
  a = app(); a.ds = Array.from({ length: 75 }, (_, i) => don('N' + i, 'gan', {}, { loi_chuc: 'Mừng', co_in: 'chua' })); await a.mo(); await a.bam(a.q('[data-sddinco]'));
  const lan = a.goi.filter(x => x[0] === 'co_banh.lay').map(x => JSON.parse(x[1].names));
  assert.deepEqual(lan.map(x => x.length), [60, 15]); assert.equal(new Set([].concat(...lan)).size, 75); assert.equal(a.dinh(), 'scrInCo');
  console.log('co_banh_1198: đạt');
})().catch(e => { console.error(e); process.exitCode = 1; });
