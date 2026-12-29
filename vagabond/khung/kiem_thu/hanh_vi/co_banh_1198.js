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
  await a.bam(a.q('[data-coxemthieu]')); assert(/A3\. Ở màn Đơn hàng/.test(a.q('[data-cothieu]').textContent));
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
  assert.equal((t.match(/fill="#7d1db5"/g) || []).length, 2, 'hai lá Obon cùng đổi màu tím');
  assert.equal((t.match(/fill="#f2b01e"/g) || []).length, 1);
  assert(/MỪNG THỌ/.test(t) && /mừng tân gia/.test(t), 'viết hoa hết là mặc định, giữ nguyên chữ thì giữ');
  assert(t.indexOf('<b>') < 0 && t.indexOf('<B>') < 0, 'chữ của khách không thành thẻ HTML');
  assert(t.indexOf('🖤') > 0 && t.indexOf('❤') < 0, 'tim đen trên cờ vàng chữ đen');
  assert(/A1 · 15h - 17h · Epi 12cm/.test(t), 'chân cờ ghi của đơn nào');

  /* Trình duyệt chặn cửa sổ thì phải nói. */
  a.g.open = () => null; await a.bam(a.q('#coIn'));
  assert(/chặn cửa sổ in/.test(a.toast.pop()));

  /* Bản đo: cờ nằm trọn trong A4, hai lá liền nhau không chồng lên nhau, chữ không tràn thân cờ. */
  const g = a.g;
  g.CO_CO.forEach(c => {
    const k = g.coKhuon(c.r), x = g.coXep(c.r), so = 400, tren = [], duoi = [];
    assert(x.moi >= 5, c.k + ' xếp được ' + x.moi + ' lá');
    for (let i = 0; i < so; i++) {
      const X = -c.r / 2 + (i + 0.5) * c.r / so, ax = Math.abs(X);
      let t1 = Infinity, d1 = -Infinity;
      for (let j = 0; j <= 600; j++) {
        const th = (k.a + k.t) * j / 600;
        [[k.ro, 0, k.a], [k.ri, 0, k.a], [k.ro - k.s, k.a - 0.07, k.a + k.t], [k.ri - k.s, k.a - 0.07, k.a + k.t]].forEach(v => {
          if (th < v[1] || th > v[2] || Math.abs(v[0] * Math.sin(th) - ax) > c.r / so) return;
          const y = -v[0] * Math.cos(th); t1 = Math.min(t1, y); d1 = Math.max(d1, y);
        });
      }
      if (t1 < Infinity) { tren.push(t1); duoi.push(d1); assert(d1 - t1 < k.nhip - 0.5, c.k + ' chồng nhau ở x=' + X); }
    }
    const cuoi = x.cho(x.moi - 1), dau = x.cho(0);
    assert(dau[0] - c.r / 2 >= 5.9 && cuoi[0] + c.r / 2 <= x.R - 5.9 && dau[1] - k.ro >= 5.9 && cuoi[1] - k.ro + k.cao <= x.C - 5.9, c.k + ' ra ngoài lề giấy');
    ['A', 'Happy Birthday', 'Chúc mừng sinh nhật bé Bắp 5 tuổi', 'Rất dài '.repeat(30).trim(), 'dòng một\ndòng hai\ndòng ba'].forEach(s => {
      const v = g.coVua(g.coChu({ chu: s }, false), k, g.coDoRong), n = v.ds.length;
      assert(n * 0.95 * v.c <= (k.ro - k.ri) * 0.85, 'cao quá thân cờ');
      v.ds.forEach((d, i) => { const r = (k.ro + k.ri) / 2 + ((n - 1) / 2 - i) * 0.95 * v.c - 0.33 * v.c; assert(g.coDoRong(d) * v.c <= 2 * k.a * r - 0.069 * c.r + 0.01, 'dòng tràn: ' + d); });
    });
  });
  const moi = g.coXep(130).moi;
  assert.equal(g.coTrang(Array.from({ length: moi + 1 }, () => ({ c: { chu: 'A', mau: 'do', ten: 'E' }, d: { ma: 'M', gio: '' } })), 130).split('<svg class="t"').length - 1, 2, 'đầy trang thì sang trang');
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
  const nhanh = async chu => { await a.bam(a.q('[data-conhanh]')); const o = a.tl.getElementById('coNhanhChu'); o.value = chu; await a.bam(a.tl.getElementById('coNhanhOk')); };
  a.dap['co_banh.tao_nhanh'] = { mau: MAU, bo: 1, co: [co('Very Cherry', 'Mừng Mẫu', 'do'), Object.assign(co('', 'Mừng bé', 'do', 'chua'), { co: '', khoa: '' })] };
  await nhanh(''); assert.equal(a.goi.filter(x => x[0] === 'co_banh.tao_nhanh').length, 0, 'trống thì không gọi máy chủ');
  a.tl.querySelectorAll('.sh').forEach(x => x.remove());
  await nhanh('Very Cherry: Mừng Mẫu\nMừng bé');
  assert.equal(a.dinh(), 'scrInCo'); assert.equal(a.q('#coIn').textContent, 'In 2 cờ · 1 trang A4'); assert(/bỏ 1 dòng/.test(a.toast.pop()));
  await nhanh('thêm'); assert.equal(a.q('#coIn').textContent, 'In 4 cờ · 1 trang A4'); assert.equal(a.dinh(), 'scrInCo');
  await a.bam(a.q('#coIn')); assert.equal((a.in[0].match(/MỪNG MẪU/g) || []).length, 2);
  console.log('co_banh_1198: đạt');
})().catch(e => { console.error(e); process.exitCode = 1; });
