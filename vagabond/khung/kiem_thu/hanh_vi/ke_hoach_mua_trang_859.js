/* Bo ca kiem HANH VI v859 (Codex #816 vong 1): man Ke hoach mua hang chay tren CA app.

   Nap NGUYEN app_bep.js nhu trang /bep (cach cua mua_vu_ngung_697.js), chi thay cua
   ra mang rawCall bang may chu gia giu dung hop dong ke_hoach_mua.xem, luu_du_ban,
   tao_yeu_cau_mua. May chu gia GIU duoc cau tra loi cua xem de dung dung canh
   "mang cham": nguoi dung go o khac trong luc man dang cho tai lai.

   Ca thao tac nhu nguoi dung: go vao o, roi o (su kien change), Tab sang o khac,
   bam chip, bam nut. Khong goi thang ham nao cua man ngoai luc mo man.

   Chay: node vagabond/khung/kiem_thu/hanh_vi/ke_hoach_mua_trang_859.js
   NGUON_APP=<tep app_bep.js khac> de chay tren ban cu (ca 1, 2, 3, 6 phai do). */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');
const dom = require('./dom_gia.js');
{
  const qsa = dom.ElementGia.prototype.querySelectorAll;
  dom.ElementGia.prototype.querySelectorAll = function (q) {
    try { return qsa.call(this, q); } catch (e) { if (/khong hieu/.test(e.message)) return []; throw e; }
  };
}
const APP = process.env.NGUON_APP || path.resolve(__dirname, '../../../public/js/app_bep.js');
const ket = { dat: 0, hong: 0, loi: [] };
let xongHet = false;
process.on('exit', () => { if (!xongHet) { console.log('  HONG  bo kiem dung giua chung'); process.exitCode = 1; } });
function bang(mo, a, b) { if (JSON.stringify(a) !== JSON.stringify(b)) throw new Error(mo + ': duoc ' + JSON.stringify(a) + ', mong ' + JSON.stringify(b)); }
function dung(mo, x) { if (!x) throw new Error(mo); }
async function ca(ten, ham) { try { await ham(); ket.dat++; } catch (e) { ket.hong++; ket.loi.push(ten + '\n         ' + (e && e.stack ? e.stack.split('\n').slice(0, 3).join('\n         ') : e)); } }
async function nghi() { for (let i = 0; i < 40; i++) await Promise.resolve(); await new Promise(r => setImmediate(r)); }

/* May chu gia: ba banh cua mot mua, moi banh can 100 g bot cho mot cai. */
function mayChu() {
  const m = {
    banh: { 'GIA-A': { ten: 'Bánh A mẫu', du_ban: null }, 'GIA-B': { ten: 'Bánh B mẫu', du_ban: null }, 'GIA-C': { ten: 'Bánh C mẫu', du_ban: 5 } },
    giuXem: false, cho: [], giuLuu: false, choLuu: [], goi: [], phieu: 0, tonBot: 0, hao: 0, hongHao: false,
    xem(mua) {
      const banh = Object.keys(m.banh).map(ma => {
        const b = m.banh[ma], co = b.du_ban != null;
        return { ma, ten: b.ten, anh: ma === 'GIA-A' ? '/files/a-mau.jpg' : '', la_hop: 0, co_du_ban: co ? 1 : 0, du_ban: co ? b.du_ban : null,
          du_ban_luc: co ? '2026-12-16 09:00:00' : '', du_ban_boi: co ? 'Người thử' : '', da_lam: 0, tu_hop: 0, can_lam: co ? b.du_ban : 0, cong_thuc: 'co' };
      });
      const can = banh.reduce((s, b) => s + b.can_lam * 100, 0), canHao = can * (1 + m.hao / 100), thieu = Math.max(0, canHao - m.tonBot);
      const nvl = can ? [{ ma: 'GIA-BOT', ten: 'Bột mẫu', anh: '', can, hao: m.hao, can_hao: canHao, ton: m.tonBot, cho_ve: 0, cho_duyet: 0, thieu, dvt: 'Gram', dvt_mua: 'Bao', he_so: 1000,
        so_mua: Math.ceil(thieu / 1000), gia_mua: 20000, tien: Math.ceil(thieu / 1000) * 20000, trang_thai: thieu ? 'thieu' : 'du', dung_cho: ['Bánh mẫu'] }] : [];
      return { cac_mua: [{ name: 'Mùa mẫu', ten_mua: 'Mùa mẫu' }, { name: 'Mùa khác', ten_mua: 'Mùa khác' }, { name: 'Mùa hai', ten_mua: 'Mùa hai' }], quyen: { mua: 1, du_ban: 1 },
        mua: { name: mua || 'Mùa mẫu', ten_mua: mua || 'Mùa mẫu', tu_ngay: '2026-12-01', den_ngay: '2027-02-01', da_dong: 0 },
        banh: mua === 'Mùa khác' ? [] : banh, btp: [{ ma: 'GIA-KEM', ten: 'Kem mẫu', anh: '', dvt: 'Gram', can: 500, ton: 0, lam: 500, me: 1000, so_me: 0.5, nhap: 0, bom: 'x', dung_cho: ['Bánh mẫu'], trang_thai: 'lam' }],
        nvl: mua === 'Mùa khác' ? [] : nvl,
        tong: { so_thieu: nvl.filter(x => x.trang_thai === 'thieu').length, tien: nvl.reduce((s, x) => s + x.tien, 0), so_chua_gia: 0, so_btp_lam: 1,
          chua_du_ban: banh.filter(b => !b.co_du_ban).map(b => b.ten), thieu_cong_thuc: [], cong_thuc_nhap: [], vong: [] } };
    },
    tha() { const c = m.cho; m.cho = []; c.forEach(f => f()); },
  };
  m.api = (ten, a) => {
    a = JSON.parse(JSON.stringify(a || {}));
    m.goi.push({ m: ten, a });
    if (ten === 'vagabond.ke_hoach_mua.xem') {
      if (m.hongXem) return Promise.reject(new Error('Mất mạng (giả)'));
      const d = m.xem(a.mua);  /* may chu tinh luc NHAN cau hoi, tra loi co the ve muon */
      if (!m.giuXem) return Promise.resolve(d);
      return new Promise(ok => m.cho.push(() => ok(d)));
    }
    if (ten === 'vagabond.ke_hoach_mua.luu_du_ban') {
      const ghi = () => JSON.parse(a.dong).forEach(x => { m.banh[x.ma].du_ban = x.du_ban === '' ? null : Number(x.du_ban); });
      if (!m.giuLuu) { ghi(); return Promise.resolve({ ok: 1, so_dong: 1 }); }
      /* Giu rieng tung luot luu: may chu ghi luc luot do duoc tha, tha theo thu tu ca kiem chon. */
      return new Promise(ok => m.choLuu.push(() => { ghi(); ok({ ok: 1, so_dong: 1 }); }));
    }
    if (ten === 'vagabond.ke_hoach_mua.luu_hao') {
      /* v881: ghi phan tram hao so che cua mot nguyen lieu. */
      if (m.hongHao) return Promise.reject(new Error('Không ghi được (giả)'));
      const ghi = () => { m.hao = Number(a.hao); };
      if (!m.giuLuu) { ghi(); return Promise.resolve({ ok: 1, ma: a.ma, hao: Number(a.hao) }); }
      return new Promise(ok => m.choLuu.push(() => { ghi(); ok({ ok: 1, ma: a.ma, hao: Number(a.hao) }); }));
    }
    if (ten === 'vagabond.ke_hoach_mua.nhap_excel') {
      /* Tep gia: doi Du ban cua GIA-A thanh 20, khong doi So mua. */
      if (String(a.that_su) === '1' && !m.tepKhongDuBan) m.banh['GIA-A'].du_ban = 20;
      return Promise.resolve({ du_ban: m.tepKhongDuBan ? [] : [{ ma: 'GIA-A', ten: 'Bánh A mẫu', du_ban: 20 }], sua: m.tepSua || {}, bo_qua: [], so_loi: 0, loi: [] });
    }
    if (ten === 'vagabond.ke_hoach_mua.tao_yeu_cau_mua') { m.phieu++; m.tonBot = 1e9; return Promise.resolve({ ok: 1, phieu: 'YC-MAU-' + m.phieu, so_mon: JSON.parse(a.dong).length }); }
    return Promise.resolve({});
  };
  return m;
}

function appMoi(rong) {
  const tl = dom.taiLieuGia();
  tl.addEventListener = () => {}; tl.readyState = 'loading';
  if (!tl.head) tl.head = tl.createElement('head');
  if (!tl.documentElement) tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const may = mayChu();
  /* O chon tep cua Nhap tu Excel: giu lai de ca kiem "chon tep" nhu nguoi dung. */
  const oTep = [];
  { const tao = tl.createElement; tl.createElement = function (t) { const e = tao.call(tl, t); if (t === 'input') { oTep.push(e); if (!e.click) e.click = () => {}; } return e; }; }
  const kho = () => { const m = {}; return { getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: k => { delete m[k]; } }; };
  const g = {
    console: { log() {}, warn() {}, error() {}, info() {} }, document: tl, innerWidth: rong ? 1366 : 390,
    navigator: { userAgent: 'node', onLine: true },
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', origin: 'https://app.x', replace() {}, reload() {} },
    history: { pushState() {}, replaceState() {}, back() {}, state: null },
    frappe: { session: { user: 'thu@vagabond.invalid' }, csrf_token: 'x' },
    localStorage: kho(), sessionStorage: kho(), fetch: () => new Promise(() => {}),
    setTimeout: () => 0, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }),
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}),
    URL, URLSearchParams, Blob, Intl, TextEncoder,
    FileReader: function () { this.readAsDataURL = function () { this.result = 'data:x;base64,QUJD'; this.onload(); }; }
  };
  g.window = g; g.self = g;
  g.__api = may.api;
  let src = fs.readFileSync(APP, 'utf8');
  const k = src.lastIndexOf('\n})();');
  src = src.slice(0, k) + '\nwindow.__k = { chay: function (c) { return eval(c); } };' + src.slice(k);
  vm.createContext(g);
  new vm.Script(src, { filename: 'app_bep.js' }).runInContext(g);
  const chay = c => g.__k.chay(c);
  chay('rawCall = function (m, a) { return window.__api(m, a); }; S.user = "thu@vagabond.invalid"; S.roles = ["System Manager"];');
  const tim = q => tl.body.querySelectorAll(q);
  const o = (loai, ma) => tim('[data-khm' + loai + ']').find(x => x.getAttribute('data-khm' + loai) === ma);
  /* Su kien noi len qua cac phan tu cha nhu trinh duyet (dispatchEvent cua cay DOM gia). */
  const ban = async (el, loai) => { el.dispatchEvent(dom.suKien(loai, {}, el)); await nghi(); };
  return {
    tl, may, chay, tim, o,
    chonTep: async () => { const e = oTep.filter(x => x.type === 'file').pop(); e.files = [{ name: 'ke-hoach.xlsx' }]; e.onchange(); await nghi(); },
    mo: async tab => { chay('KHM.d = null; KHM.mua = null; KHM.sua = {}; S.stack = [scrKeHoachMua]; scrKeHoachMua({ tab: "' + tab + '" })'); await nghi(); },
    /* Nguoi dung dung vao o va go (chua roi o). */
    /* Cay DOM gia khong co defaultValue: dat nhu trinh duyet (chu luc man ve o ra). */
    go: async (el, chu) => { if (el.defaultValue === undefined) el.defaultValue = el.value; el.focus(); el.value = chu; await ban(el, 'input'); },
    /* Roi o: con tro sang o ke (Tab) TRUOC, roi trinh duyet moi ban change cho o vua roi. */
    roi: async (el, sang) => { if (sang) { if (sang.defaultValue === undefined) sang.defaultValue = sang.value; sang.focus(); } await ban(el, 'change'); },
    bam: el => ban(el, 'click'),
    /* v881: bam nut hao, go CHU vao hop nhap THAT roi bam Xong (null la bam Thoi). Tra ve cau loi hop dang hien
       (rong la hop da dong). Hop con mo vi chu sai thi bam Thoi de dong. */
    suaHao: async (nut, chu) => {
      await ban(nut, 'click');
      const inp = tim('#hqIn')[0];
      if (!inp) return 'KHONG MO HOP';
      if (chu === null) { await ban(tim('[data-hqx]')[0], 'click'); return ''; }
      inp.value = chu;
      await ban(tim('[data-hqok]')[0], 'click');
      if (!tim('#hqIn').length) return '';
      const loi = (tim('#hqLoi')[0] || {}).textContent || 'HOP CON MO';
      await ban(tim('[data-hqx]')[0], 'click');
      return loi;
    },
    chu: () => tl.body.textContent || '',
    hao: () => may.goi.filter(x => x.m === 'vagabond.ke_hoach_mua.luu_hao').map(x => x.a),
    luu: () => may.goi.filter(x => x.m === 'vagabond.ke_hoach_mua.luu_du_ban').map(x => JSON.parse(x.a.dong)[0]),
  };
}

(async function () {
  await ca('1. Go o A, Tab sang o B va go trong luc man cho tai lai (mang cham): tai lai ve KHONG xoa so dang go o B; roi o B thi luu dung so', async () => {
    const a = appMoi();
    await a.mo('db');
    dung('mo vao tab Du ban, co o cua ba banh', a.o('db', 'GIA-A') && a.o('db', 'GIA-B') && a.o('db', 'GIA-C'));
    a.may.giuXem = true;
    await a.go(a.o('db', 'GIA-A'), '12');
    await a.roi(a.o('db', 'GIA-A'), a.o('db', 'GIA-B'));   /* Tab sang B: luu A xong, man goi tai lai, cau tra loi con treo */
    bang('da luu A', a.luu(), [{ ma: 'GIA-A', du_ban: 12 }]);
    bang('dang cho mot luot tai lai', a.may.cho.length, 1);
    await a.go(a.o('db', 'GIA-B'), '7');             /* nguoi dung da Tab sang B va go */
    a.may.tha(); await nghi();                        /* cau tra loi tai lai ve muon */
    const b = a.o('db', 'GIA-B');
    bang('o B con nguyen so dang go', b.value, '7');
    dung('con tro van o B', a.tl.activeElement === b);
    bang('o A hien so da luu', a.o('db', 'GIA-A').value, '12');
    a.may.giuXem = false;
    await a.roi(b);
    bang('roi o B: luu dung 7', a.luu(), [{ ma: 'GIA-A', du_ban: 12 }, { ma: 'GIA-B', du_ban: 7 }]);
    bang('may chu giu ca hai so', [a.may.banh['GIA-A'].du_ban, a.may.banh['GIA-B'].du_ban], [12, 7]);
    bang('man hien ca hai so sau luot tai cuoi', [a.o('db', 'GIA-A').value, a.o('db', 'GIA-B').value], ['12', '7']);
  });

  await ca('2. Tab nhanh qua ba o (ba luot luu noi nhau, cac luot tai lai ve lon xon): khong mat so nao, man khop may chu', async () => {
    const a = appMoi();
    await a.mo('db');
    a.may.giuXem = true;
    await a.go(a.o('db', 'GIA-A'), '3'); await a.roi(a.o('db', 'GIA-A'), a.o('db', 'GIA-B'));
    await a.go(a.o('db', 'GIA-B'), '4'); await a.roi(a.o('db', 'GIA-B'), a.o('db', 'GIA-C'));
    await a.go(a.o('db', 'GIA-C'), '9');             /* dang go C, chua roi o */
    /* Tha cac cau tra loi theo thu tu NGUOC: cau cu ve sau cung. */
    const cho = a.may.cho; a.may.cho = [];
    cho.reverse().forEach(f => f()); await nghi();
    bang('o C con so dang go', a.o('db', 'GIA-C').value, '9');
    bang('A, B hien so da luu (cau tra loi cu ve muon khong de so moi)', [a.o('db', 'GIA-A').value, a.o('db', 'GIA-B').value], ['3', '4']);
    a.may.giuXem = false;
    await a.roi(a.o('db', 'GIA-C'));
    bang('ba luot luu dung ba so', a.luu().map(x => x.ma + '=' + x.du_ban), ['GIA-A=3', 'GIA-B=4', 'GIA-C=9']);
    bang('man khop may chu', ['GIA-A', 'GIA-B', 'GIA-C'].map(m => a.o('db', m).value), ['3', '4', '9']);
  });

  await ca('3. O go sai (chu) roi sang o khac luu duoc: tai lai khong xoa chu go sai, vien do con, khong goi luu cho o sai', async () => {
    const a = appMoi();
    await a.mo('db');
    await a.go(a.o('db', 'GIA-A'), 'mười'); await a.roi(a.o('db', 'GIA-A'));
    bang('o sai khong goi luu', a.luu(), []);
    await a.go(a.o('db', 'GIA-B'), '6'); await a.roi(a.o('db', 'GIA-B'), a.o('db', 'GIA-C'));
    bang('luu o dung', a.luu(), [{ ma: 'GIA-B', du_ban: 6 }]);
    bang('chu go sai con nguyen de nguoi dung sua', a.o('db', 'GIA-A').value, 'mười');
    dung('vien do con', /b3261e/.test(String(a.o('db', 'GIA-A').style.borderColor)));
  });

  await ca('4. Xoa trang o da co so: luu thanh chua co du ban; so 0 la so da nhap', async () => {
    const a = appMoi();
    await a.mo('db');
    await a.go(a.o('db', 'GIA-C'), ''); await a.roi(a.o('db', 'GIA-C'));
    await a.go(a.o('db', 'GIA-A'), '0'); await a.roi(a.o('db', 'GIA-A'));
    bang('hai luot luu', a.luu(), [{ ma: 'GIA-C', du_ban: '' }, { ma: 'GIA-A', du_ban: 0 }]);
    bang('man: C trong, A la 0', [a.o('db', 'GIA-C').value, a.o('db', 'GIA-A').value], ['', '0']);
  });

  await ca('5. Nhap du ban xong sang tab Nguyen lieu, sua So mua, bam Tao yeu cau mua, dong y: goi dung cua voi so da sua va so thieu dang thay', async () => {
    const a = appMoi();
    await a.mo('db');
    await a.go(a.o('db', 'GIA-A'), '20'); await a.roi(a.o('db', 'GIA-A'), a.o('db', 'GIA-B'));
    await a.bam(a.tim('[data-khmtab]').find(x => x.getAttribute('data-khmtab') === 'nvl'));
    const o = a.o('sl', 'GIA-BOT');
    bang('so may goi y: (20 + 5) banh x 100 g = 2,5 kg, lam tron len 3 bao', o.value, '3');
    await a.go(o, '4');
    const nut = a.tl.getElementById('khmTao');
    dung('nut ghi so mon', nut && /Tạo yêu cầu mua 1 món/.test(nut.textContent));
    await a.bam(nut);
    const y = a.tim('[data-hkok]')[0];
    dung('hoi xac nhan truoc khi tao', !!y);
    await a.bam(y); await nghi();
    const goi = a.may.goi.filter(x => x.m === 'vagabond.ke_hoach_mua.tao_yeu_cau_mua');
    bang('goi mot lan', goi.length, 1);
    bang('dong gui len', JSON.parse(goi[0].a.dong), [{ ma: 'GIA-BOT', sl: 4, thieu: 2500 }]);
    dung('sau khi tao man tai lai, het nut Tao', !a.tl.getElementById('khmTao'));
  });

  await ca('6. Man rong (may tinh): ca ba bang deu co anh mon hoac o giu cho o cot ten', async () => {
    const a = appMoi(true);
    await a.mo('db');
    for (const tab of ['db', 'nvl', 'btp']) {
      await a.bam(a.tim('[data-khmtab]').find(x => x.getAttribute('data-khmtab') === tab));
      const dong = a.tim('.khm-bang')[0] ? a.tim('.khm-bang')[0].querySelectorAll('tr').filter(tr => tr.querySelectorAll('td').length) : [];
      dung('bang ' + tab + ' co dong', dong.length > 0);
      dong.forEach(tr => dung('bang ' + tab + ': dong thieu anh mon', tr.querySelectorAll('.imm').length === 1));
    }
    await a.bam(a.tim('[data-khmtab]').find(x => x.getAttribute('data-khmtab') === 'db'));
    dung('banh co anh thi hien anh that', a.tim('.khm-bang')[0].querySelectorAll('img').length === 1);
  });

  await ca('7. Doi mua trong luc luot tai cu con treo: cau tra loi cua mua cu ve muon khong de len man cua mua moi', async () => {
    const a = appMoi();
    await a.mo('db');
    a.may.giuXem = true;
    await a.go(a.o('db', 'GIA-A'), '8'); await a.roi(a.o('db', 'GIA-A'), a.o('db', 'GIA-B'));   /* tai lai mua mau dang treo */
    const cu = a.may.cho; a.may.cho = [];
    await a.bam(a.tim('[data-khmmua]').find(x => x.getAttribute('data-khmmua') === 'Mùa khác'));
    a.may.tha(); await nghi();                        /* mua khac ve truoc */
    cu.forEach(f => f()); await nghi();               /* mua mau ve sau */
    dung('man dang o mua khac, khong con o cua mua mau', !a.o('db', 'GIA-A'));
    bang('chip mua dang chon', a.tim('[data-khmmua]').filter(x => /(^| )on( |$)/.test(x.className)).map(x => x.getAttribute('data-khmmua')), ['Mùa khác']);
  });

  await ca('8. Roi man trong luc luot tai dau con treo: cau tra loi ve muon khong ve de len man dang dung', async () => {
    const a = appMoi();
    a.may.giuXem = true;
    a.chay('KHM.d = null; KHM.mua = null; KHM.sua = {}; go(function () { return scrKeHoachMua({ tab: "db" }); })'); await nghi();
    a.chay('go(function () { frame("Màn khác", \'<div id="manKhac">khac</div>\'); })'); await nghi();
    dung('dang dung o man khac', a.tim('#manKhac').length === 1);
    a.may.tha(); await nghi();
    dung('man khac con nguyen sau khi cau tra loi cu ve', a.tim('#manKhac').length === 1);
    dung('khong co o Du ban nao bi ve len man khac', !a.o('db', 'GIA-A'));
  });

  await ca('9. Nhap tu Excel doi Du ban cua A; trong luc man cho tai lai, go o B: tai lai ve KHONG xoa so dang go o B, o A hien so cua tep; roi o B thi luu dung so', async () => {
    const a = appMoi();
    await a.mo('db');
    await a.bam(a.tim('#khmNhap')[0]);
    await a.chonTep();
    a.may.giuXem = true;
    await a.bam(a.tim('[data-hkok]')[0]);              /* dong y nhap: may ghi, roi tai lai (cau tra loi con treo) */
    dung('luot tai lai sau nhap dang treo', a.may.cho.length === 1);
    dung('trong luc cho, o Du ban van con tren man', !!a.o('db', 'GIA-B'));
    await a.go(a.o('db', 'GIA-B'), '7');
    a.may.tha(); await nghi();
    bang('o B con nguyen so dang go', a.o('db', 'GIA-B').value, '7');
    bang('o A hien so cua tep', a.o('db', 'GIA-A').value, '20');
    a.may.giuXem = false;
    await a.roi(a.o('db', 'GIA-B'));
    bang('roi o B thi luu dung so', a.luu().map(x => [x.ma, String(x.du_ban)]), [['GIA-B', '7']]);
  });

  await ca('10. Nhap tu Excel, roi o B NGAY trong luc man cho tai lai: khong vo, so cua B duoc luu', async () => {
    const a = appMoi();
    await a.mo('db');
    await a.bam(a.tim('#khmNhap')[0]);
    await a.chonTep();
    a.may.giuXem = true;
    await a.bam(a.tim('[data-hkok]')[0]);
    await a.go(a.o('db', 'GIA-B'), '9');
    await a.roi(a.o('db', 'GIA-B'));
    bang('B duoc luu ngay ca khi man dang cho', a.luu().map(x => [x.ma, String(x.du_ban)]), [['GIA-B', '9']]);
    a.may.giuXem = false; a.may.tha(); await nghi(); a.may.tha(); await nghi();
    bang('sau khi moi luot ve: o B giu so da luu', a.o('db', 'GIA-B').value, '9');
    bang('o A hien so cua tep', a.o('db', 'GIA-A').value, '20');
  });

  await ca('11. Tep Excel doi ca Du ban lan So mua; roi o B trong luc cho tai lai (luot luu B vuot luot tai sau nhap): So mua cua tep van duoc dien', async () => {
    const a = appMoi();
    a.may.tepSua = { 'GIA-BOT': 8 };
    await a.mo('db');
    await a.bam(a.tim('#khmNhap')[0]);
    await a.chonTep();
    a.may.giuXem = true;
    await a.bam(a.tim('[data-hkok]')[0]);
    await a.go(a.o('db', 'GIA-B'), '9');
    await a.roi(a.o('db', 'GIA-B'));
    a.may.giuXem = false; a.may.tha(); await nghi(); a.may.tha(); await nghi();
    await a.bam(a.tim('[data-khmtab]').find(x => x.getAttribute('data-khmtab') === 'nvl'));
    bang('o So mua cua bot hien so trong tep', a.o('sl', 'GIA-BOT').value, '8');
  });

  await ca('12. Tep Excel co So mua, khong ai go gi trong luc cho: man sang tab Nguyen lieu, o So mua hien so cua tep', async () => {
    const a = appMoi();
    a.may.tepSua = { 'GIA-BOT': 8 };
    await a.mo('db');
    await a.bam(a.tim('#khmNhap')[0]);
    await a.chonTep();
    await a.bam(a.tim('[data-hkok]')[0]);
    bang('o So mua cua bot hien so trong tep', a.o('sl', 'GIA-BOT') && a.o('sl', 'GIA-BOT').value, '8');
  });

  await ca('13. Tep Excel co So mua; trong luc cho tai lai nguoi dung go tay o So mua do: so go tay thang so cua tep', async () => {
    const a = appMoi();
    a.may.tepSua = { 'GIA-BOT': 8 };
    await a.mo('nvl');
    await a.bam(a.tim('#khmNhap')[0]);
    await a.chonTep();
    a.may.giuXem = true;
    await a.bam(a.tim('[data-hkok]')[0]);
    await a.go(a.o('sl', 'GIA-BOT'), '5');
    a.may.giuXem = false; a.may.tha(); await nghi();
    bang('o So mua giu so go tay', a.o('sl', 'GIA-BOT').value, '5');
  });

  await ca('14. Luu A roi luu B khi mang cham: hai luot luu gui LAN LUOT dung thu tu go, ke hoach tinh lai sau luot luu cuoi cung hoan tat, du ca A lan B', async () => {
    const a = appMoi();
    await a.mo('db');
    a.may.giuLuu = true;
    await a.go(a.o('db', 'GIA-A'), '12'); await a.roi(a.o('db', 'GIA-A'), a.o('db', 'GIA-B'));
    await a.go(a.o('db', 'GIA-B'), '7'); await a.roi(a.o('db', 'GIA-B'));
    bang('chi luot luu A dang o may chu, B xep hang sau', a.luu().map(x => x.ma), ['GIA-A']);
    const soXem = () => a.may.goi.filter(x => /ke_hoach_mua\.xem/.test(x.m)).length, truoc = soXem();
    let c = a.may.choLuu; a.may.choLuu = []; c.forEach(f => f()); await nghi();
    bang('A xong thi B moi gui', a.luu().map(x => x.ma), ['GIA-A', 'GIA-B']);
    bang('con luot luu cho thi chua tai lai', soXem(), truoc);
    c = a.may.choLuu; a.may.choLuu = []; c.forEach(f => f()); await nghi();
    bang('luot luu cuoi xong thi tai lai dung mot lan', soXem(), truoc + 1);
    bang('may chu giu ca hai so', [a.may.banh['GIA-A'].du_ban, a.may.banh['GIA-B'].du_ban], [12, 7]);
    bang('o A, o B tren man', [a.o('db', 'GIA-A').value, a.o('db', 'GIA-B').value], ['12', '7']);
    await a.bam(a.tim('[data-khmtab]').find(x => x.getAttribute('data-khmtab') === 'nvl'));
    bang('goi y mua tinh du (12 + 7 + 5) banh = 2400 g = 3 bao', a.o('sl', 'GIA-BOT').value, '3');
  });

  await ca('16. Sua CUNG mot o hai lan lien nhau khi mang cham (12 roi 15): may chu nhan dung thu tu, so cuoi la 15', async () => {
    const a = appMoi();
    await a.mo('db');
    a.may.giuLuu = true;
    await a.go(a.o('db', 'GIA-A'), '12'); await a.roi(a.o('db', 'GIA-A'));
    await a.go(a.o('db', 'GIA-A'), '15'); await a.roi(a.o('db', 'GIA-A'));
    for (let i = 0; i < 3; i++) { const c = a.may.choLuu; a.may.choLuu = []; c.forEach(f => f()); await nghi(); }
    bang('may chu giu so cuoi', a.may.banh['GIA-A'].du_ban, 15);
    bang('o A tren man', a.o('db', 'GIA-A').value, '15');
  });

  await ca('15. Con luot luu Du ban chua xong ma bam Tao yeu cau mua: may bao cho, KHONG goi tao phieu', async () => {
    const a = appMoi();
    await a.mo('nvl');
    a.may.giuLuu = true;
    await a.bam(a.tim('[data-khmtab]').find(x => x.getAttribute('data-khmtab') === 'db'));
    await a.go(a.o('db', 'GIA-A'), '12'); await a.roi(a.o('db', 'GIA-A'));
    await a.bam(a.tim('[data-khmtab]').find(x => x.getAttribute('data-khmtab') === 'nvl'));
    await a.bam(a.tim('#khmTao')[0]);
    bang('khong co hop hoi va khong goi tao phieu', [a.tim('[data-hkok]').length, a.may.goi.filter(x => /tao_yeu_cau_mua/.test(x.m)).length], [0, 0]);
    const c = a.may.choLuu; a.may.choLuu = []; c.forEach(f => f()); await nghi();
    await a.bam(a.tim('#khmTao')[0]);
    dung('luu xong thi bam lai duoc: hop hoi hien', a.tim('[data-hkok]').length === 1);
  });

  const thaLuu = async a => { for (let i = 0; i < 4; i++) { const c = a.may.choLuu; a.may.choLuu = []; c.forEach(f => f()); await nghi(); } };

  await ca('17. O dang co 5, sua thanh 12 roi sua LAI ve 5 khi luot luu 12 chua xong: ca hai luot deu duoc luu, so cuoi tren may chu la 5', async () => {
    const a = appMoi();
    await a.mo('db');
    a.may.giuLuu = true;
    await a.go(a.o('db', 'GIA-C'), '12'); await a.roi(a.o('db', 'GIA-C'));
    await a.go(a.o('db', 'GIA-C'), '5'); await a.roi(a.o('db', 'GIA-C'));
    await thaLuu(a);
    bang('may chu nhan du hai luot theo thu tu', a.luu().map(x => String(x.du_ban)), ['12', '5']);
    bang('so cuoi tren may chu', a.may.banh['GIA-C'].du_ban, 5);
    bang('o tren man', a.o('db', 'GIA-C').value, '5');
  });

  await ca('18. O dang trong, go 12 roi XOA TRANG khi luot luu 12 chua xong: luot xoa cung duoc luu, may chu ve chua co du ban', async () => {
    const a = appMoi();
    await a.mo('db');
    a.may.giuLuu = true;
    await a.go(a.o('db', 'GIA-A'), '12'); await a.roi(a.o('db', 'GIA-A'));
    await a.go(a.o('db', 'GIA-A'), ''); await a.roi(a.o('db', 'GIA-A'));
    await a.go(a.o('db', 'GIA-A'), ''); await a.roi(a.o('db', 'GIA-A'));   /* roi o lan nua khong doi gi: khong gui them */
    await thaLuu(a);
    bang('may chu nhan dung hai luot', a.luu().map(x => String(x.du_ban)), ['12', '']);
    bang('may chu ve chua co du ban', a.may.banh['GIA-A'].du_ban, null);
    bang('o tren man trong', a.o('db', 'GIA-A').value, '');
  });

  await ca('19. Luu xong nhung may con dang tinh lai ke hoach: bam Tao yeu cau mua thi bao cho; trong luc do co luot luu khac xong thi may tinh lai them mot luot', async () => {
    const a = appMoi();
    await a.mo('db');
    a.may.giuXem = true;
    await a.go(a.o('db', 'GIA-A'), '12'); await a.roi(a.o('db', 'GIA-A'), a.o('db', 'GIA-B'));   /* luu A xong, tai lai con treo */
    await a.bam(a.tim('[data-khmtab]').find(x => x.getAttribute('data-khmtab') === 'nvl'));
    await a.bam(a.tim('#khmTao')[0]);
    bang('dang tinh lai thi khong mo hop hoi', a.tim('[data-hkok]').length, 0);
    await a.bam(a.tim('[data-khmtab]').find(x => x.getAttribute('data-khmtab') === 'db'));
    await a.go(a.o('db', 'GIA-B'), '7'); await a.roi(a.o('db', 'GIA-B'));                        /* luu B xong trong luc luot tai cua A con treo */
    a.may.tha(); await nghi();                                                                  /* luot tai cua A ve (chua co B) */
    a.may.giuXem = false; a.may.tha(); await nghi();
    await a.bam(a.tim('[data-khmtab]').find(x => x.getAttribute('data-khmtab') === 'nvl'));
    bang('ke hoach cuoi tinh du (12 + 7 + 5) banh = 3 bao', a.o('sl', 'GIA-BOT').value, '3');
    await a.bam(a.tim('#khmTao')[0]);
    bang('tinh xong thi bam duoc', a.tim('[data-hkok]').length, 1);
  });

  await ca('20. Luu A = 12 xong, tep Excel doi A thanh 20, roi go lai A = 12: luot go lai van duoc luu (so cho luu cu khong con giu)', async () => {
    const a = appMoi();
    await a.mo('db');
    await a.go(a.o('db', 'GIA-A'), '12'); await a.roi(a.o('db', 'GIA-A'));
    await a.bam(a.tim('#khmNhap')[0]);
    await a.chonTep();
    await a.bam(a.tim('[data-hkok]')[0]);
    bang('sau nhap o A la 20', a.o('db', 'GIA-A').value, '20');
    await a.go(a.o('db', 'GIA-A'), '12'); await a.roi(a.o('db', 'GIA-A'));
    bang('may chu ve 12', a.may.banh['GIA-A'].du_ban, 12);
  });

  await ca('21. May con dang tinh lai mua cu thi doi sang mua khac, sua va luu Du ban o mua moi: ke hoach mua MOI duoc tinh lai, cac nut mo lai', async () => {
    const a = appMoi();
    await a.mo('db');
    a.may.giuXem = true;
    await a.go(a.o('db', 'GIA-A'), '12'); await a.roi(a.o('db', 'GIA-A'));          /* luu A xong, luot tai lai cua Mua mau con treo */
    const cu = a.may.cho; a.may.cho = [];
    await a.bam(a.tim('[data-khmmua]').find(x => x.getAttribute('data-khmmua') === 'Mùa hai'));
    a.may.tha(); await nghi();                                                      /* Mua hai mo xong */
    await a.go(a.o('db', 'GIA-B'), '7'); await a.roi(a.o('db', 'GIA-B'));          /* luu B o Mua hai */
    cu.forEach(f => f()); await nghi();                                             /* loi dap cua Mua mau ve muon */
    a.may.giuXem = false; a.may.tha(); await nghi(); a.may.tha(); await nghi();
    bang('man dang o Mua hai', a.tim('[data-khmmua]').filter(x => /(^| )on( |$)/.test(x.className)).map(x => x.getAttribute('data-khmmua')), ['Mùa hai']);
    await a.bam(a.tim('[data-khmtab]').find(x => x.getAttribute('data-khmtab') === 'nvl'));
    bang('ke hoach Mua hai tinh du (12 + 7 + 5) banh = 3 bao', a.o('sl', 'GIA-BOT').value, '3');
    await a.bam(a.tim('#khmTao')[0]);
    bang('tinh xong thi nut Tao yeu cau mua bam duoc', a.tim('[data-hkok]').length, 1);
  });

  await ca('22. Luot tinh lai sau luu bi loi mang: may bao chua tinh lai duoc va CHUA cho tao yeu cau mua; bam lam moi xong thi bam duoc', async () => {
    const a = appMoi();
    await a.mo('db');
    a.may.hongXem = true;
    await a.go(a.o('db', 'GIA-A'), '12'); await a.roi(a.o('db', 'GIA-A'));
    a.may.hongXem = false;
    await a.bam(a.tim('[data-khmtab]').find(x => x.getAttribute('data-khmtab') === 'nvl'));
    await a.bam(a.tim('#khmTao')[0]);
    bang('ke hoach con la so cu: khong mo hop hoi', a.tim('[data-hkok]').length, 0);
    await a.bam(a.tim('#vgbTai')[0]);
    bang('lam moi xong: goi y tinh du (12 + 5) banh = 2 bao', a.o('sl', 'GIA-BOT').value, '2');
    await a.bam(a.tim('#khmTao')[0]);
    bang('tinh lai duoc roi thi bam duoc', a.tim('[data-hkok]').length, 1);
  });

  await ca('24. Tep Excel chi doi So mua, luot tinh lai sau nhap bi loi mang: KHONG tao phieu bang so cu; lam moi xong thi o hien so cua tep va tao phieu dung so do', async () => {
    const a = appMoi();
    a.may.tepSua = { 'GIA-BOT': 8 }; a.may.tepKhongDuBan = true;
    await a.mo('nvl');
    await a.bam(a.tim('#khmNhap')[0]);
    await a.chonTep();
    a.may.hongXem = true;
    await a.bam(a.tim('[data-hkok]')[0]);
    a.may.hongXem = false;
    await a.bam(a.tim('#khmTao')[0]);
    bang('khong mo hop hoi, khong goi tao phieu', [a.tim('[data-hkok]').length, a.may.goi.filter(x => /tao_yeu_cau_mua/.test(x.m)).length], [0, 0]);
    await a.bam(a.tim('#vgbTai')[0]);
    bang('lam moi xong: o So mua hien so cua tep', a.o('sl', 'GIA-BOT').value, '8');
    await a.bam(a.tim('#khmTao')[0]);
    await a.bam(a.tim('[data-hkok]')[0]);
    bang('phieu tao dung so cua tep', a.may.goi.filter(x => /tao_yeu_cau_mua/.test(x.m)).map(x => JSON.parse(x.a.dong).map(d => d.sl)), [[8]]);
  });

  await ca('23. Nhap Excel xong, may con dang tinh lai: bam Tao yeu cau mua thi bao cho; roi man luc do roi mo lai thi cac nut khong bi khoa', async () => {
    const a = appMoi();
    await a.mo('nvl');
    await a.bam(a.tim('#khmNhap')[0]);
    await a.chonTep();
    a.may.giuXem = true;
    await a.bam(a.tim('[data-hkok]')[0]);
    await a.bam(a.tim('#khmTao')[0]);
    bang('dang tinh lai sau nhap thi khong mo hop hoi', a.tim('[data-hkok]').length, 0);
    a.chay('go(function () { frame("Màn khác", \'<div id="manKhac">khac</div>\'); })'); await nghi();
    a.may.giuXem = false; a.may.tha(); await nghi();
    dung('man khac con nguyen', a.tim('#manKhac').length === 1);
    await a.mo('nvl');
    await a.bam(a.tim('#khmTao')[0]);
    bang('mo lai man thi nut bam duoc', a.tim('[data-hkok]').length, 1);
  });

  /* ---------- v881: hao so che ---------- */
  await ca('25. Bam nut Them hao so che, go 10: may chu nhan dung ma va so, ke hoach tinh lai, the hien phep cong va so thieu moi', async () => {
    const a = appMoi();
    await a.mo('nvl');   /* GIA-C du ban 5 -> can 500 g bot */
    const nut = a.o('hao', 'GIA-BOT');
    dung('co nut hao tren the nguyen lieu', nut && /Thêm hao sơ chế/.test(nut.textContent));
    bang('hop dong sau khi go 10', await a.suaHao(nut, '10'), '');
    bang('gui dung ma va so', a.hao(), [{ ma: 'GIA-BOT', hao: 10 }]);
    const n2 = a.o('hao', 'GIA-BOT');
    dung('nut doi chu theo so moi: ' + n2.textContent, /Hao sơ chế 10%/.test(n2.textContent));
    dung('the noi ro phep cong', /\+ hao 10% =/.test(a.chu()));
    bang('mo hinh tren man la so da cong hao', a.chay('[KHM.d.nvl[0].can, KHM.d.nvl[0].can_hao, KHM.d.nvl[0].thieu]'), [500, 550, 550]);
    dung('ke hoach tren man la so cuoi', a.chay('KHM.daTai === KHM.soGhi && KHM.dangGhi === 0'));
  });

  await ca('26. Luot luu hao chua xong ma bam Tao yeu cau mua: KHONG tao phieu bang so chua cong hao; luu xong, tinh lai xong thi bam duoc', async () => {
    const a = appMoi();
    await a.mo('nvl');
    a.may.giuLuu = true;
    await a.suaHao(a.o('hao', 'GIA-BOT'), '20');
    bang('luot luu hao dang cho', a.may.choLuu.length, 1);
    await a.bam(a.tim('#khmTao')[0]);
    bang('khong mo hop hoi, khong goi tao phieu', [a.tim('[data-hkok]').length, a.may.goi.filter(x => /tao_yeu_cau_mua/.test(x.m)).length], [0, 0]);
    a.may.giuXem = true;
    a.may.choLuu.shift()(); await nghi();
    await a.bam(a.tim('#khmTao')[0]);
    bang('dang tinh lai sau luu hao thi van chua cho tao', a.tim('[data-hkok]').length, 0);
    a.may.giuXem = false; a.may.tha(); await nghi();
    bang('tinh lai xong: thieu da gom hao 20%', a.chay('KHM.d.nvl[0].thieu'), 600);
    await a.bam(a.tim('#khmTao')[0]);
    bang('bay gio mo hop hoi', a.tim('[data-hkok]').length, 1);
  });

  await ca('27. Bam Thoi, go so sai (-5, 125, chu, 1e2, ba so le) hoac go lai dung so cu: KHONG goi may chu; -5 va 2,5 KHONG bi doc thanh 5 va 25 (Codex #836)', async () => {
    const a = appMoi();
    await a.mo('nvl');
    bang('bam Thoi', await a.suaHao(a.o('hao', 'GIA-BOT'), null), '');
    for (const sai of ['-5', '125', 'nhiều', '1e2', '2,555', '5 5', '100,5']) {
      dung('go ' + sai + ' thi hop giu lai va bao loi', /từ 0 tới 100/.test(await a.suaHao(a.o('hao', 'GIA-BOT'), sai)));
    }
    bang('go 0 khi dang 0: dong hop, khong goi', await a.suaHao(a.o('hao', 'GIA-BOT'), '0'), '');
    bang('de trong khi dang 0: dong hop, khong goi', await a.suaHao(a.o('hao', 'GIA-BOT'), ''), '');
    bang('khong lan nao goi may chu', a.hao(), []);
    bang('go 2,5 thi luu dung 2,5', await a.suaHao(a.o('hao', 'GIA-BOT'), '2,5'), '');
    bang('may chu nhan 2.5, khong phai 25', a.hao(), [{ ma: 'GIA-BOT', hao: 2.5 }]);
    dung('nut ghi 2,5%: ' + a.o('hao', 'GIA-BOT').textContent, /Hao sơ chế 2,5%/.test(a.o('hao', 'GIA-BOT').textContent));
    bang('go 8% thi luu 8', await a.suaHao(a.o('hao', 'GIA-BOT'), '8%'), '');
    bang('lan luu thu hai la 8', a.hao()[1], { ma: 'GIA-BOT', hao: 8 });
    dung('cac nut khong bi khoa', a.chay('KHM.daTai === KHM.soGhi && KHM.dangGhi === 0'));
  });

  await ca('28. Luu hao bi may chu tu choi: so tren man giu nguyen, cac nut khong bi khoa', async () => {
    const a = appMoi();
    await a.mo('nvl');
    a.may.hongHao = true;
    await a.suaHao(a.o('hao', 'GIA-BOT'), '15');
    bang('da thu gui mot lan', a.hao().length, 1);
    dung('nut van la Them hao so che', /Thêm hao sơ chế/.test(a.o('hao', 'GIA-BOT').textContent));
    await a.bam(a.tim('#khmTao')[0]);
    bang('van tao yeu cau mua duoc', a.tim('[data-hkok]').length, 1);
  });

  await ca('29. Man rong (may tinh): bang Nguyen lieu co cot Hao so che va cot Ton Kho tong, nut hao bam duoc', async () => {
    const a = appMoi(true);
    await a.mo('nvl');
    dung('dau bang co hai cot moi', /Hao sơ chế/.test(a.chu()) && /Tồn Kho tổng/.test(a.chu()));
    await a.suaHao(a.o('hao', 'GIA-BOT'), '5');
    bang('gui dung so', a.hao(), [{ ma: 'GIA-BOT', hao: 5 }]);
    dung('o Can ca mua ghi ca so theo cong thuc', /công thức/.test(a.chu()));
  });

  await ca('30. Dang co luot luu Du ban chua xong ma bam nut hao: may bao cho, KHONG mo hop hoi', async () => {
    const a = appMoi();
    await a.mo('db');
    a.may.giuLuu = true;
    await a.go(a.o('db', 'GIA-A'), '3');
    await a.roi(a.o('db', 'GIA-A'));
    a.chay('khmSuaHao("GIA-BOT")'); await nghi();
    bang('khong mo hop, khong goi', [a.tim('#hqIn').length, a.hao().length], [0, 0]);
  });

  xongHet = true;
  console.log('Bo ca kiem HANH VI v859: man Ke hoach mua hang tren ca app');
  ket.loi.forEach(l => console.log('  HONG  ' + l));
  console.log(ket.dat + ' ca dat, ' + ket.hong + ' ca hong, tong ' + (ket.dat + ket.hong) + ' ca.');
  if (ket.hong) process.exitCode = 1;
}());
