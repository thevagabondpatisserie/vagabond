#!/usr/bin/env node
/* Bộ tự kiểm SEO và GEO của web khách (anh Việt 04/12/2026).

   Đọc từng trang như máy tìm kiếm (HTML gốc, không chạy JavaScript, giả Googlebot và
   Bingbot) rồi như khách (Chromium khổ 390 px), kiểm robots.txt, sơ đồ trang, tệp khoá
   IndexNow, và in một bảng kết quả.

   Chạy:
     node cong_cu/kiem_seo.cjs --goc https://thevagabondpatisserie.com --che-do ngay --dich /tmp/seo
     node cong_cu/kiem_seo.cjs --goc http://127.0.0.1:8000 --che-do pr --moc cong_cu/seo/moc_preview.json --dich /tmp/seo
   --goc      địa chỉ máy phục vụ. Khác tên miền thật (site preview trên CI) thì mọi yêu cầu
              mang đầu Host của tên miền thật để máy chủ phát đúng trang khách.
   --che-do   pr: chỉ trượt (mã 1) khi một trang đang đạt bị tụt so với mốc (mất H1, mất
              title, số chữ máy đọc giảm quá nửa); mọi lỗi khác là cảnh báo.
              ngay: trượt khi có lỗi chưa nằm trong danh sách da_biet của tệp cấu hình.
   --moc      tệp mốc (kết quả lần đạt gần nhất). --ghi-moc: ghi lại mốc từ lần chạy này.
   --khoa-indexnow  khoá IndexNow để kiểm tệp khoá mở được (bỏ trống thì ghi "chưa kiểm").
   --khong-trinh-duyet  bỏ phần đọc như khách (máy không có Playwright).

   Ngưỡng và danh sách trang nằm ở cong_cu/seo/cau_hinh.json. Phép thuần (đọc HTML, kiểm
   một trang, kiểm robots, so mốc) xuất ra để ca kiểm gọi: vagabond/khung/kiem_thu/hanh_vi. */
'use strict';
const fs = require('fs');
const path = require('path');
const http = require('http');
const https = require('https');

/* ---------------- phép thuần: đọc HTML ---------------- */
const giaiMa = s => String(s || '').replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"')
  .replace(/&#(\d+);/g, (_m, n) => String.fromCodePoint(+n)).replace(/&#x([0-9a-f]+);/gi, (_m, n) => String.fromCodePoint(parseInt(n, 16))).replace(/&#39;|&apos;/g, "'");
const chuTran = h => giaiMa(String(h || '').replace(/<[^>]*>/g, ' ')).replace(/\s+/g, ' ').trim();
const thuocTinh = (the, ten) => { const m = new RegExp('\\b' + ten + '\\s*=\\s*("([^"]*)"|\'([^\']*)\'|([^\\s>]+))', 'i').exec(the || ''); return m ? giaiMa(m[2] !== undefined ? m[2] : (m[3] !== undefined ? m[3] : m[4])) : null; };
function docHtml(html) {
  const h = String(html || '');
  const dau = (/<head[\s>][\s\S]*?<\/head>/i.exec(h) || [''])[0];
  const title = (/<title[^>]*>([\s\S]*?)<\/title>/i.exec(h) || [null, null])[1];
  const meta = ten => { const re = /<meta\b[^>]*>/gi; let m; while ((m = re.exec(h))) { if ((thuocTinh(m[0], 'name') || '').toLowerCase() === ten) return thuocTinh(m[0], 'content'); } return null; };
  let canonical = null; { const re = /<link\b[^>]*>/gi; let m; while ((m = re.exec(dau))) { if ((thuocTinh(m[0], 'rel') || '').toLowerCase() === 'canonical') canonical = thuocTinh(m[0], 'href'); } }
  const h1 = []; { const re = /<h1\b[^>]*>([\s\S]*?)<\/h1>/gi; let m; while ((m = re.exec(h))) h1.push(chuTran(m[1])); }
  const jsonld = []; { const re = /<script\b[^>]*type\s*=\s*["']application\/ld\+json["'][^>]*>([\s\S]*?)<\/script>/gi; let m;
    while ((m = re.exec(h))) { try { const d = JSON.parse(m[1]); (Array.isArray(d) ? d : (d['@graph'] || [d])).forEach(x => jsonld.push(x)); } catch (e) { jsonld.push({'@type': 'HONG'}); } } }
  /* Số chữ máy đọc được: thân trang, bỏ head, script, style, noscript, template, svg, footer. */
  let than = h.replace(/<head[\s>][\s\S]*?<\/head>/i, '');
  for (const the of ['script', 'style', 'noscript', 'template', 'svg', 'footer']) than = than.replace(new RegExp('<' + the + '\\b[\\s\\S]*?<\\/' + the + '>', 'gi'), ' ');
  return {title: title === null ? null : chuTran(title), moTa: meta('description'), robots: meta('robots'), canonical, h1, jsonld, chu: chuTran(than).length};
}
const loaiLd = x => [].concat((x && x['@type']) || []);
function kiemProduct(ds) {
  const p = ds.find(x => loaiLd(x).includes('Product'));
  if (!p) return ['thiếu Product'];
  const o = [].concat(p.offers || [])[0] || {};
  const thieu = [];
  if (!p.name) thieu.push('tên'); if (![].concat(p.image || []).length) thieu.push('ảnh');
  if (!(Number(o.price) > 0)) thieu.push('giá'); if (o.priceCurrency !== 'VND') thieu.push('VND');
  if (!o.availability) thieu.push('availability'); if (!p.brand) thieu.push('brand');
  return thieu.map(x => 'Product thiếu ' + x);
}
function kiemTiem(ds) {
  const t = ds.find(x => loaiLd(x).some(l => /Bakery|LocalBusiness|Store|Restaurant|CafeOrCoffeeShop|FoodEstablishment/.test(l)));
  if (!t) return ['thiếu thông tin tiệm'];
  const thieu = [];
  if (!t.name) thieu.push('tên'); if (!t.address) thieu.push('địa chỉ'); if (!t.telephone) thieu.push('số điện thoại');
  if (!t.openingHours && !t.openingHoursSpecification) thieu.push('giờ mở cửa');
  return thieu.map(x => 'thông tin tiệm thiếu ' + x);
}

/* ---------------- phép thuần: kiểm một trang ---------------- */
/* tr: {duong, ma, chuyen:[...], html}. Trả {duong, ma, h1, title, moTa, chu, jsonld, loi:[], canhBao:[]}. */
function kiemTrang(tr, ch, goc) {
  const ng = ch.nguong, d = docHtml(tr.html), loi = [], cb = [];
  if (tr.ma !== 200) loi.push('mã trả về ' + tr.ma);
  if ((tr.chuyen || []).length > 3) loi.push('chuyển hướng ' + tr.chuyen.length + ' lần');
  if (tr.vong) loi.push('vòng chuyển hướng');
  const h1 = d.h1.filter(x => x);
  if (d.h1.length !== 1) loi.push(d.h1.length ? 'có ' + d.h1.length + ' H1' : 'không có H1'); else if (!h1.length) loi.push('H1 rỗng');
  if (!d.title) loi.push('không có title'); else if (d.title.length < ng.title_ngan_nhat || d.title.length > ng.title_dai_nhat) cb.push('title dài ' + d.title.length + ' ký tự');
  if (!d.moTa) cb.push('không có description'); else if (d.moTa.length < ng.mo_ta_ngan_nhat || d.moTa.length > ng.mo_ta_dai_nhat) cb.push('description dài ' + d.moTa.length + ' ký tự');
  if (d.robots && /noindex/i.test(d.robots)) loi.push('có noindex');
  const mong = Object.entries(ch.canonical_duoc_khac || {}).find(([k]) => (k.endsWith('/') ? tr.duong.startsWith(k) : tr.duong === k));
  if (!d.canonical) cb.push('không có canonical');
  else {
    const c = d.canonical.replace(/^https?:\/\/[^/]+/, '') || '/';
    if (mong ? !(mong[1].endsWith('/') ? c.startsWith(mong[1]) : c === mong[1]) : c !== tr.duong) cb.push('canonical trỏ ' + c);
    if (!d.canonical.startsWith(goc)) cb.push('canonical khác tên miền: ' + d.canonical.slice(0, 60));
  }
  let ld = d.jsonld.map(x => loaiLd(x).join('+')).filter(Boolean).join(', ');
  if (d.jsonld.some(x => loaiLd(x).includes('HONG'))) loi.push('JSON-LD hỏng cú pháp');
  if (tr.duong.startsWith('/mon/')) kiemProduct(d.jsonld).forEach(x => cb.push(x));
  if (tr.duong === '/') kiemTiem(d.jsonld).forEach(x => cb.push(x));
  return {duong: tr.duong, ma: tr.ma, h1: d.h1, title: d.title, moTa: d.moTa, chu: d.chu, jsonld: ld, loi, canhBao: cb};
}
/* Title, description trùng giữa các trang (trang /banh là bản của trang chủ, được trùng). */
function kiemTrung(ds, ch) {
  for (const [khoa, ten] of [['title', 'title'], ['moTa', 'description']]) {
    const nhom = {};
    ds.filter(t => t.ma === 200 && t[khoa] && !(ch.canonical_duoc_khac || {})[t.duong]).forEach(t => { (nhom[t[khoa]] = nhom[t[khoa]] || []).push(t); });
    Object.values(nhom).filter(n => n.length > 1).forEach(n => n.forEach(t => t.canhBao.push(ten + ' trùng ' + n.filter(x => x !== t).map(x => x.duong).join(', '))));
  }
}
/* robots.txt: có dòng Sitemap; không chặn cả site với từng bot (nhóm riêng của bot, không có thì nhóm *). */
function kiemRobots(chu, ch) {
  const loi = [], nhom = []; let cur = null, vuaUa = false;
  String(chu || '').split(/\r?\n/).forEach(dong => {
    const m = /^\s*([A-Za-z-]+)\s*:\s*(.*?)\s*(#.*)?$/.exec(dong); if (!m) return;
    const k = m[1].toLowerCase(), v = m[2];
    if (k === 'user-agent') { if (!vuaUa) { cur = {ua: [], cam: [], cho: []}; nhom.push(cur); } cur.ua.push(v.toLowerCase()); vuaUa = true; return; }
    vuaUa = false;
    if (cur && k === 'disallow') cur.cam.push(v); if (cur && k === 'allow') cur.cho.push(v);
  });
  if (!/^\s*sitemap\s*:\s*\S+/im.test(chu || '')) loi.push('robots.txt thiếu dòng Sitemap');
  (ch.bot_khong_duoc_chan || []).forEach(bot => {
    const g = nhom.find(x => x.ua.includes(bot.toLowerCase())) || nhom.find(x => x.ua.includes('*'));
    if (g && g.cam.some(c => c === '/' || c === '/*') && !g.cho.includes('/')) loi.push('robots.txt chặn ' + bot);
  });
  return loi;
}
/* Các đường cần đọc: sơ đồ trang, trang thêm của cấu hình, và mọi trang trong mốc (Codex #653:
   trang rơi khỏi sơ đồ trang vẫn phải được đọc để biết nó còn sống không). */
function duongCanDoc(trongSoDo, ch, moc) {
  return [...new Set([...(trongSoDo || []), ...((ch && ch.trang_them) || []), ...Object.keys(moc || {})])];
}
/* So với mốc: trang đang đạt bị tụt. trongSoDo (nếu truyền): trang trong mốc mà không còn trong
   sơ đồ trang (trừ trang thêm của cấu hình) cũng là tụt; trang trong mốc không có kết quả cũng vậy. */
function soMoc(ds, moc, ch, trongSoDo) {
  const tut = [];
  ds.forEach(t => {
    const m = (moc || {})[t.duong]; if (!m) return;
    if (m.h1 && !(t.h1.length === 1 && t.h1[0])) tut.push(t.duong + ': mất H1');
    if (m.title && !t.title) tut.push(t.duong + ': mất title');
    if (m.chu > 0 && t.chu < m.chu * ch.nguong.chu_giam_qua) tut.push(t.duong + ': số chữ máy đọc giảm từ ' + m.chu + ' còn ' + t.chu);
    if (m.ma === 200 && t.ma !== 200) tut.push(t.duong + ': mã trả về ' + t.ma);
  });
  const coKq = new Set(ds.map(t => t.duong)), them = new Set((ch && ch.trang_them) || []);
  Object.keys(moc || {}).forEach(d => {
    if (!coKq.has(d)) tut.push(d + ': không có trong lần kiểm');
    if (trongSoDo && !them.has(d) && !trongSoDo.includes(d)) tut.push(d + ': không còn trong sơ đồ trang');
  });
  return tut;
}
/* Lỗi mới của lần kiểm mỗi sáng: lỗi đọc như máy, lỗi chung (dòng "LỖI: "), và lỗi đọc như khách
   khi khách không mở được trang hoặc không thấy H1 (Codex #653); lỗi console chỉ là cảnh báo.
   Lỗi nằm trong da_biet của cấu hình thì bỏ qua. */
const KHACH_LA_LOI = /^khách không (mở được trang|thấy H1)/;
function loiMoiCua(ds, chung, ch) {
  const daBiet = new Set((ch && ch.da_biet) || []);
  return [...ds.flatMap(t => [...(t.loi || []), ...(t.khach || []).filter(x => KHACH_LA_LOI.test(x))].map(x => t.duong + ': ' + x)),
    ...(chung || []).filter(x => x.startsWith('LỖI: ')).map(x => x.slice(5))].filter(x => !daBiet.has(x));
}
const taoMoc = ds => Object.fromEntries(ds.filter(t => t.ma === 200).map(t => [t.duong, {ma: 200, h1: t.h1.length === 1 && !!t.h1[0], title: !!t.title, chu: t.chu}]));
const o = s => String(s === null || s === undefined ? '' : s).replace(/\|/g, '/').replace(/\s+/g, ' ');
function bang(ds, chung, tieuDe) {
  const dong = ['## ' + tieuDe, '', '| Trang | Mã | H1 | Title | Description | Chữ máy đọc | JSON-LD | Ghi chú |', '|---|---:|---|---|---|---:|---|---|'];
  ds.forEach(t => dong.push('| ' + [t.duong, t.ma, o(t.h1.join(' / ')).slice(0, 60), o(t.title).slice(0, 70) + (t.title ? ' (' + t.title.length + ')' : ''),
    t.moTa ? t.moTa.length + ' ký tự' : 'không có', t.chu, o(t.jsonld) || 'không có',
    o([...t.loi.map(x => 'LỖI: ' + x), ...t.canhBao, ...(t.khach || [])].join('; ')) || 'đạt'].join(' | ') + ' |'));
  dong.push('', '**Chung:** ' + (chung.length ? chung.join('; ') : 'robots.txt, sơ đồ trang đạt'));
  return dong.join('\n') + '\n';
}

/* ---------------- phần chạm mạng ---------------- */
function lay(url, dau, lan = 0, chuoi = []) {
  return new Promise(xong => {
    const u = new URL(url), lib = u.protocol === 'https:' ? https : http;
    const rq = lib.request({hostname: u.hostname, port: u.port || (u.protocol === 'https:' ? 443 : 80), path: u.pathname + u.search, method: 'GET', headers: dau, timeout: 30000}, r => {
      const than = []; r.on('data', c => than.push(c));
      r.on('end', () => {
        const noi = r.headers.location;
        if ([301, 302, 303, 307, 308].includes(r.statusCode) && noi) {
          const tiep = new URL(noi, url); const moi = u.origin + tiep.pathname + tiep.search;
          if (chuoi.includes(moi) || lan >= 6) return xong({ma: r.statusCode, chuyen: chuoi.concat([moi]), vong: true, html: '', cuoi: moi});
          return lay(moi, dau, lan + 1, chuoi.concat([r.statusCode + ' ' + tiep.pathname])).then(xong);
        }
        xong({ma: r.statusCode, chuyen: chuoi, html: Buffer.concat(than).toString('utf8'), cuoi: u.pathname});
      });
    });
    rq.on('timeout', () => rq.destroy(new Error('quá 30 giây'))); rq.on('error', e => xong({ma: 0, chuyen: chuoi, html: '', loiMang: String(e.message || e), cuoi: u.pathname})); rq.end();
  });
}

async function chay(th) {
  const ch = JSON.parse(fs.readFileSync(th.cauHinh || path.join(__dirname, 'seo/cau_hinh.json'), 'utf8'));
  const gocThat = 'https://' + ch.mien, goc = (th.goc || gocThat).replace(/\/$/, ''), laThat = new URL(goc).hostname === ch.mien;
  const dau = ua => Object.assign({'User-Agent': ua, Accept: 'text/html,*/*'}, laThat ? {} : {Host: ch.mien, 'X-Forwarded-Host': ch.mien, 'X-Forwarded-Proto': 'https'});
  const bot = Object.entries(ch.may_doc), chung = [];
  /* robots.txt và sơ đồ trang */
  const rb = await lay(goc + '/robots.txt', dau(bot[0][1]));
  if (rb.ma !== 200) chung.push('LỖI: robots.txt trả mã ' + rb.ma); else kiemRobots(rb.html, ch).forEach(x => chung.push('LỖI: ' + x));
  const sm = await lay(goc + '/sitemap.xml', dau(bot[0][1]));
  const trongSoDo = sm.ma === 200 ? [...sm.html.matchAll(/<loc>\s*([^<\s]+)\s*<\/loc>/g)].map(m => giaiMa(m[1]).replace(/^https?:\/\/[^/]+/, '') || '/') : [];
  if (sm.ma !== 200) chung.push('LỖI: sitemap.xml trả mã ' + sm.ma); else if (!trongSoDo.length) chung.push('LỖI: sitemap.xml không có URL nào');
  const moc = th.moc && fs.existsSync(th.moc) ? JSON.parse(fs.readFileSync(th.moc, 'utf8')) : null;
  const duong = duongCanDoc(trongSoDo, ch, th.cheDo === 'pr' ? moc : null);
  /* đọc như máy */
  const ds = [];
  for (const d of duong) {
    const kq = await lay(goc + d, dau(bot[0][1]));
    const t = kiemTrang({duong: d, ma: kq.ma, chuyen: kq.chuyen, vong: kq.vong, html: kq.html}, ch, gocThat);
    if (kq.loiMang) t.loi.push('không mở được: ' + kq.loiMang);
    if (kq.chuyen.length) t.canhBao.push('chuyển hướng: ' + kq.chuyen.join(' rồi '));
    if (trongSoDo.includes(d) && kq.ma !== 200) t.loi.push('URL trong sơ đồ trang không trả 200');
    for (const [ten, ua] of bot.slice(1)) {
      const k2 = await lay(goc + d, dau(ua)), d2 = docHtml(k2.html);
      if (k2.ma !== kq.ma || d2.title !== t.title || Math.abs(d2.chu - t.chu) > Math.max(40, t.chu * 0.1)) t.canhBao.push(ten + ' nhận trang khác ' + bot[0][0] + ' (mã ' + k2.ma + ', ' + d2.chu + ' chữ)');
    }
    ds.push(t);
  }
  kiemTrung(ds, ch);
  /* link /mon kiểu mã cũ phải chuyển 301 về đường dẫn chữ (chỉ có trên site thật) */
  if (laThat) for (const d of ch.mon_ma_cu || []) {
    const kq = await lay(goc + d, dau(bot[0][1]));
    const dung = kq.chuyen.length === 1 && kq.chuyen[0].startsWith('301 ') && kq.ma === 200 && kq.cuoi !== d;
    chung.push((dung ? '' : 'LỖI: ') + d + (dung ? ' chuyển 301 về ' + kq.cuoi : ' không chuyển 301 về đường dẫn chữ (mã ' + kq.ma + ', ' + (kq.chuyen.join(' rồi ') || 'không chuyển') + ')'));
  }
  /* tệp khoá IndexNow */
  if (th.khoaIndexnow) {
    const k = await lay(goc + '/' + th.khoaIndexnow + '.txt', dau(bot[1] ? bot[1][1] : bot[0][1]));
    if (k.ma !== 200 || k.html.trim() !== th.khoaIndexnow) chung.push('LỖI: tệp khoá IndexNow không mở được (mã ' + k.ma + ')'); else chung.push('tệp khoá IndexNow mở được');
  } else chung.push('tệp khoá IndexNow: chưa kiểm (chưa truyền khoá)');
  /* đọc như khách: Chromium 390 px */
  const dich = th.dich || path.join(process.cwd(), 'ket-qua-seo'); fs.mkdirSync(path.join(dich, 'anh'), {recursive: true});
  if (!th.khongTrinhDuyet) {
    let pw = null; try { pw = require('playwright'); } catch (e) { chung.push('đọc như khách: bỏ qua, máy không có Playwright'); }
    if (pw) {
      const u = new URL(goc), tro = laThat ? [] : ['--host-resolver-rules=MAP ' + ch.mien + ' ' + u.hostname + (u.port ? ':' + u.port : '')];
      const br = await pw.chromium.launch({args: tro});
      const c = await br.newContext({viewport: {width: 390, height: 844}, locale: 'vi-VN', timezoneId: 'Asia/Ho_Chi_Minh', ignoreHTTPSErrors: true});
      for (const t of ds.filter(x => x.ma === 200)) {
        const p = await c.newPage(), loi = []; t.khach = [];
        p.on('pageerror', e => loi.push(String(e.message || e).slice(0, 120)));
        p.on('console', m => { if (m.type() === 'error' && !/favicon|Failed to load resource/.test(m.text())) loi.push(m.text().slice(0, 120)); });
        try {
          await p.goto((laThat ? goc : 'http://' + ch.mien) + t.duong, {waitUntil: 'domcontentloaded', timeout: 45000});
          // 06/12/2026: trang đặt bánh dựng sẵn H1 của mọi tab, tab đang ẩn đứng trước trong
          // DOM (Ưu đãi, Tuyển dụng). Chỉ xét H1 khách đang thấy, không lấy H1 đầu tiên.
          const co = await p.locator('h1:visible').first().waitFor({state: 'visible', timeout: 15000}).then(() => true, () => false);
          if (!co) t.khach.push('khách không thấy H1 hiện ra');
          await p.waitForTimeout(1500);
          await p.screenshot({path: path.join(dich, 'anh', (t.duong === '/' ? 'trang-chu' : t.duong.slice(1).replace(/[^a-zA-Z0-9-]+/g, '_')) + '.jpg'), type: 'jpeg', quality: 70});
        } catch (e) { t.khach.push('khách không mở được trang: ' + String(e.message || e).slice(0, 100)); }
        if (loi.length) t.khach.push('lỗi console: ' + [...new Set(loi)].slice(0, 2).join(' / '));
        await p.close();
      }
      await br.close();
    }
  }
  /* kết quả */
  const tut = soMoc(ds, moc, ch, sm.ma === 200 ? trongSoDo : null);
  const loiMoi = loiMoiCua(ds, chung, ch);
  let md = bang(ds, chung, 'Tự kiểm SEO: ' + goc + (laThat ? '' : ' (site preview, Host ' + ch.mien + ')'));
  md += '\n' + (th.cheDo === 'ngay' ? (loiMoi.length ? '**Lỗi mới (' + loiMoi.length + '):**\n' + loiMoi.map(x => '- ' + x).join('\n') : '**Không có lỗi mới.**')
    : (moc ? (tut.length ? '**Trang đang đạt bị tụt (' + tut.length + '), PR trượt:**\n' + tut.map(x => '- ' + x).join('\n') : '**Không trang nào tụt so với mốc.**') : '**Chưa có tệp mốc, chỉ ghi kết quả.**')) + '\n';
  fs.writeFileSync(path.join(dich, 'bang.md'), md);
  fs.writeFileSync(path.join(dich, 'ket-qua.json'), JSON.stringify({goc, luc: new Date().toISOString(), trang: ds, chung, tut, loiMoi}, null, 1));
  fs.writeFileSync(path.join(dich, 'moc.json'), JSON.stringify(taoMoc(ds), null, 1) + '\n');
  // In mốc một dòng ra log để chép vào tệp mốc khi không tải được artifact.
  console.log('MOC_SEO ' + JSON.stringify(taoMoc(ds)));
  if (th.ghiMoc && th.moc) fs.writeFileSync(th.moc, JSON.stringify(taoMoc(ds), null, 1) + '\n');
  if (process.env.GITHUB_STEP_SUMMARY) fs.appendFileSync(process.env.GITHUB_STEP_SUMMARY, md + '\n');
  console.log(md);
  return th.cheDo === 'ngay' ? (loiMoi.length ? 1 : 0) : (tut.length ? 1 : 0);
}

module.exports = {docHtml, kiemTrang, kiemTrung, kiemRobots, soMoc, taoMoc, bang, kiemProduct, kiemTiem, chuTran, duongCanDoc, loiMoiCua};
if (require.main === module) {
  const a = process.argv.slice(2), lay1 = k => { const i = a.indexOf(k); return i >= 0 ? a[i + 1] : undefined; };
  /* Codex #653: chế độ pr mà tệp mốc truyền vào không có thì dừng, không ngầm cho qua (thiếu mốc
     thì không gì so được, cổng luôn xanh). Ghi mốc lần đầu thì truyền thêm --ghi-moc. */
  if ((lay1('--che-do') || 'pr') === 'pr' && lay1('--moc') && !a.includes('--ghi-moc') && !fs.existsSync(lay1('--moc'))) {
    console.error('Không có tệp mốc ' + lay1('--moc') + '. Chế độ pr cần mốc để so; chạy một lần với --ghi-moc trên site đang đạt để tạo mốc.');
    process.exit(2);
  }
  chay({goc: lay1('--goc'), cheDo: lay1('--che-do') || 'pr', dich: lay1('--dich'), moc: lay1('--moc'), ghiMoc: a.includes('--ghi-moc'), cauHinh: lay1('--cau-hinh'),
    khoaIndexnow: lay1('--khoa-indexnow') || process.env.VGB_INDEXNOW_KHOA || '', khongTrinhDuyet: a.includes('--khong-trinh-duyet')})
    .then(ma => { process.exitCode = ma; }, e => { console.error(e); process.exitCode = 2; });
}
