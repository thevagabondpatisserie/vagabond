/* v830: nút "Gỡ hoá đơn đã nối" trên màn phiếu chi chạy thật trên DOM giả.
 *
 * Cắt đúng hai hàm pvKhoiGoHd, pvNoiGoHd từ nguồn 04-tao-phieu.js, vẽ khối,
 * bấm nút như kế toán: chọn tờ, ghi lý do, xác nhận. Kiểm: bấm hai lần chỉ
 * một yêu cầu; mất phản hồi thì bấm lại giữ đúng mã lần; thôi ở bước lý do
 * hay xác nhận thì không gọi máy chủ. Dữ liệu giả.
 *
 *   node vagabond/khung/kiem_thu/hanh_vi/go_hoa_don_830.js
 */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const dg = require('./dom_gia.js');
const NGUON = process.env.NGUON_TAO_PHIEU || path.resolve(__dirname, '../../../public/js/bep/04-tao-phieu.js');
const src = fs.readFileSync(NGUON, 'utf8');
function cat(ten) {
  const i = src.indexOf('function ' + ten + '(');
  assert(i >= 0, 'thieu ham ' + ten);
  const j = src.indexOf('\n}\n', i);
  return src.slice(i, j + 3);
}
const CODE = cat('pvKhoiGoHd') + cat('pvNoiGoHd');

let dat = 0, hong = 0;
async function ca(ten, f) {
  try { await f(); dat++; console.log('  DAT   ' + ten); }
  catch (e) { hong++; console.log('  HONG  ' + ten + '\n        ' + (e && e.stack || e)); }
}

function moi(o) {
  o = o || {};
  const tl = dg.taiLieuGia();
  const goi = [], bao = [];
  let soMa = 0;
  const c = {
    console, JSON, Number, String, Promise, document: tl,
    h: x => String(x == null ? '' : x), money: x => String(x),
    busy: () => {}, toast: x => bao.push(x), baoTin: x => bao.push(x), errMsg: e => (e && e.message) || '',
    go: () => { c.__ve = (c.__ve || 0) + 1; },
    scrPayView: () => {},
    hsMaLanCanCoc: () => 'CC-ma-lan-gia-' + (++soMa),
    hoiChon: async () => (o.chon === undefined ? 'PI-GIA-2' : o.chon),
    hoiChu: async (t, n, m, tc) => {
      c.__hoiChu = tc;
      return o.lyDo === undefined ? 'noi nham, dung ra phieu tra truoc' : o.lyDo;
    },
    hoiCo: async () => (o.dongY === undefined ? true : o.dongY),
    api: async (m, a) => {
      goi.push({ m, a: JSON.parse(JSON.stringify(a)) });
      await new Promise(r => setImmediate(r));
      if (o.loi && goi.length <= o.loi) throw new Error('Mat phan hoi');
      return { ok: 1, hoa_don: a.hoa_don, tien: 150000, payment_entry: a.payment_entry };
    },
  };
  vm.createContext(c);
  vm.runInContext(CODE, c);
  return { c, tl, goi, bao };
}

function ve(m, ds) {
  const khung = new dg.ElementGia('div');
  khung.innerHTML = m.c.pvKhoiGoHd(ds);
  m.tl.body.children = [khung];
  khung.parentNode = m.tl.body;
  m.c.pvNoiGoHd(ds, 'APP-GIA-1');
  return m.tl.getElementById('pvGoHd');
}

const DS = [{ hoa_don: 'PI-GIA-1', tien: 50000 }, { hoa_don: 'PI-GIA-2', tien: 150000 }];

(async () => {
  await ca('khoi ve du to va nut Go hoa don da noi', async () => {
    const m = moi();
    const html = m.c.pvKhoiGoHd(DS);
    assert(html.includes('PI-GIA-1') && html.includes('PI-GIA-2'));
    assert(html.includes('Gỡ hoá đơn đã nối'));
    assert(html.includes('bút toán chi giữ nguyên'));
    assert(m.c.pvKhoiGoHd(null, 'Loi doc').includes('Loi doc'));
  });

  await ca('bam hai lan lien chi gui mot yeu cau, dung to, ly do, ma lan', async () => {
    const m = moi();
    const nut = ve(m, DS);
    await Promise.all([nut.onclick(), nut.onclick()]);
    const g = m.goi.filter(x => x.m === 'vagabond.coc_app.go_hoa_don_da_noi');
    assert.equal(g.length, 1);
    assert.deepStrictEqual(g[0].a, { payment_entry: 'APP-GIA-1', hoa_don: 'PI-GIA-2',
      ly_do: 'noi nham, dung ra phieu tra truoc', ma_lan: 'CC-ma-lan-gia-1' });
    assert.equal(m.c.__ve, 1);
  });

  await ca('mat phan hoi roi bam lai giu dung ma lan', async () => {
    const m = moi({ loi: 1 });
    const nut = ve(m, DS);
    await nut.onclick();
    assert.equal(nut.disabled, false);
    await nut.onclick();
    const g = m.goi.filter(x => x.m === 'vagabond.coc_app.go_hoa_don_da_noi');
    assert.equal(g.length, 2);
    assert.equal(g[0].a.ma_lan, g[1].a.ma_lan);
  });

  await ca('thoi o buoc chon to, ly do hoac xac nhan thi khong goi may chu', async () => {
    for (const o of [{ chon: null }, { lyDo: null }, { dongY: false }]) {
      const m = moi(o);
      await ve(m, DS).onclick();
      assert.equal(m.goi.length, 0, JSON.stringify(o));
    }
  });

  await ca('o ly do bat buoc va chan duoi 5 ky tu', async () => {
    const m = moi();
    await ve(m, DS).onclick();
    const tc = m.c.__hoiChu;
    assert.equal(tc.bat_buoc, true);
    assert(tc.kiem('abc'));
    assert.equal(tc.kiem('noi nham'), '');
  });

  await ca('mot to thi khong hoi chon to', async () => {
    const m = moi({ chon: 'KHONG-DUOC-GOI' });
    await ve(m, [DS[0]]).onclick();
    assert.equal(m.goi[0].a.hoa_don, 'PI-GIA-1');
  });

  console.log('\n' + dat + ' ca dat, ' + hong + ' ca hong');
  process.exit(hong ? 1 : 0);
})();
