/* Gia lap trang dat banh de CHAY THAT ma nguon trong node, khong can trinh
   duyet, khong can goi mang.

   Vi sao can: bo kiem cua #205 vong mot chi doc chuoi trong ma nguon de doan
   hanh vi. Codex bat duoc ba loi ma cach do khong the thay: dong ho doc sai
   thoi diem, ngay lech sau nua dem, va bam mot ngay da bi coi la chot ca
   khung gio. Ba loi do chi lo ra khi CHAY that va TUA duoc dong ho.

   Cach dung:
     node gia_lap_trang.js <duong-dan-banh.html> <ISO gio ban dau> <ma kich ban> [JSON sessionStorage nap san]

   Ma kich ban chay trong cung pham vi voi ma cua trang, nen goi thang duoc
   pick(), pickSlot(), drawCoDate(), mocGioNhan()... Trong kich ban co san:
     TUA(soPhut)   tua dong ho toi truoc
     DAT(iso)      dat lai dong ho
     EL('#id')     lay phan tu gia lap
     RA(obj)       in ket qua ra stdout dang JSON

   KHONG dung file nay lam bang chung ve giao dien: no khong tinh CSS, khong
   do duoc kich thuoc. Phan do kiem bang trinh duyet that, ghi trong PR. */

// Màn nghiệp vụ dùng cây DOM của bộ hành vi, cùng điểm vào chạy Node.
// Nhánh này kiểm thao tác; ảnh và CSS vẫn phải kiểm bằng trình duyệt.
if (process.argv[2] === '--quyen-vao-b2a') {
  require('./hanh_vi/quyen_vao_b2a.cjs').main().catch(e => { console.error(e); process.exitCode = 1; });
  return;
}

if (process.argv[2] === '--quyen-bo-phan') {
  require('./hanh_vi/quyen_bo_phan_1128.cjs').main().catch(e => { console.error(e); process.exitCode = 1; });
  return;
}

if (process.argv[2] === '--phan-quyen-a') {
  process.argv.splice(2, 1);
  require('./hanh_vi/phan_quyen_a_1113.cjs').main().catch(e => { console.error(e); process.exitCode = 1; });
  return;
}

if (process.argv[2] === '--don-vi-mua') {
  require('./hanh_vi/don_vi_mua_nut_1143.cjs').main().catch(e => { console.error(e); process.exitCode = 1; });
  return;
}

if (process.argv[2] === '--in-thu') {
  process.argv.splice(2, 1);
  require('./hanh_vi/in_thu_1385.cjs').main().catch(e => { console.error(e); process.exitCode = 1; });
  return;
}

if (process.argv[2] === '--man-khach-phu-kin') {
  require('./hanh_vi/man_khach_phu_kin_1407.cjs').main().catch(e => { console.error(e); process.exit(1); });
  return;
}
if (process.argv[2] === '--man-khach') {
  process.argv.splice(2, 1);
  require('./hanh_vi/man_khach_1367.cjs').main().catch(e => { console.error(e); process.exitCode = 1; });
  return;
}

if (process.argv[2] === '--tach-ly') {
  process.argv.splice(2, 1);
  require('./hanh_vi/tach_ly_trang.cjs').main().catch(e => { console.error(e); process.exitCode = 1; });
  return;
}

if (process.argv[2] === '--pha-thu') {
  require('./hanh_vi/pha_thu_1323.cjs').main().catch(e => { console.error(e.message); process.exitCode = 1; });
  return;
}

if (process.argv[2] === '--combo-the-don') {
  require('./hanh_vi/combo_the_don_1365.cjs').main().catch(e => { console.error(e); process.exitCode = 1; });
  return;
}

if (process.argv[2] === '--cua-tinh-tien') {
  require('./hanh_vi/cua_tinh_tien_1369.cjs').main().catch(e => { console.error(e); process.exitCode = 1; });
  return;
}

if (process.argv[2] === '--chup-quay') {
  process.argv.splice(2, 1);
  require('./hanh_vi/chup_quay_1311.cjs').main().catch(e => { console.error(e); process.exitCode = 1; });
  return;
}

if (process.argv[2] === '--nham-pt') {
  process.argv.splice(2, 1);
  require('./hanh_vi/nham_pt_1307.cjs').main().catch(e => { console.error(e); process.exitCode = 1; });
  return;
}

if (process.argv[2] === '--xin-trung') {
  require('./hanh_vi/xin_trung_1148.cjs').main().catch(e => { console.error(e); process.exitCode = 1; });
  return;
}

if (process.argv[2] === '--sua-gia-mua') {
  require('./hanh_vi/sua_gia_app_1164.cjs').main().catch(e => { console.error(e); process.exitCode = 1; });
  return;
}

if (process.argv[2] === '--bo-sao-ke') {
  const r = require('child_process').spawnSync(process.execPath,
    [require('path').join(__dirname, 'hanh_vi/bo_sao_ke_476.js')], {stdio:'inherit'});
  process.exit(r.status == null ? 1 : r.status);
}

const fs = require('fs');
const vm = require('vm');

const duong = process.argv[2];
const gioDau = process.argv[3];
const kichBan = process.argv[4];

const html = fs.readFileSync(duong, 'utf8');
const m = html.match(/<script>([\s\S]*)<\/script>/);
if (!m) { throw new Error('khong thay khoi script trong trang'); }
let ma = fs.readFileSync(require('path').join(require('path').dirname(duong), '../public/web_order/chu.js'), 'utf8').split('(function ()')[0] + '\n' + m[1];

/* Cat cac loi goi khoi dong o cuoi tep: chung nap du lieu qua mang va dat
   nhip 60 giay, khong lien quan gi den viec dang kiem.
   Codex #450: RIENG phucHoiGio() la mot buoc cua luc tai trang (khong goi
   mang) nen giu lai, dung thu tu: sau lan ve dau, truoc kich ban. Cat ca no
   di thi kich ban phai tu goi lai phucHoiGio(), va chinh viec do da che mat
   loi lan ve dau xoa gio da cat (gio khong bao gio khoi phuc duoc). */
{
	const duoi = ma.match(/\nnapTonQuay\(\);[\s\S]*$/);
	ma = ma.replace(/\nnapTonQuay\(\);[\s\S]*$/, '\n');
	if (duoi && /^phucHoiGio\(\);$/m.test(duoi[0])) ma += 'phucHoiGio();\n';
}

/* ---------------- DONG HO DIEU KHIEN DUOC ---------------- */
let lech = 0;                       /* mili giay cong them vao dong ho that */
const goc = new Date(gioDau).getTime();
const batDau = Date.now();
const DateThat = Date;
function bayGio() { return goc + lech + (Date.now === nowGia ? 0 : 0); }
let hienTai = goc;

class DateGia extends DateThat {
	constructor(...a) {
		if (a.length === 0) { super(hienTai); } else { super(...a); }
	}
	static now() { return hienTai; }
}
function nowGia() { return hienTai; }

/* ---------------- DOM GIA LAP ---------------- */
function lamClassList(el) {
	const bo = new Set();
	return {
		add: c => bo.add(c),
		remove: c => bo.delete(c),
		toggle: (c, b) => { if (b === undefined) { bo.has(c) ? bo.delete(c) : bo.add(c); } else { b ? bo.add(c) : bo.delete(c); } },
		contains: c => bo.has(c),
		_bo: bo
	};
}

const kho = new Map();

function taoEl(ten) {
	const el = {
		id: ten,
		innerHTML: '',
		textContent: '',
		value: '',
		src: '',
		scrollTop: 0,
		hidden: false,
		style: {},
		dataset: {},
		classList: lamClassList(),
		_thuoc: {},
		_daTro: false,
		focus() { el._daTro = true; GHI.troVao = ten; },
		blur() { el._daTro = false; },
		setAttribute(k, v) { el._thuoc[k] = String(v); },
		getAttribute(k) { return k in el._thuoc ? el._thuoc[k] : null; },
		removeAttribute(k) { delete el._thuoc[k]; },
		addEventListener() {},
		removeEventListener() {},
		scrollIntoView() { GHI.keo = ten; },
		children: [],
        appendChild(child) { el.children.push(child); child.parentElement=el; return child; },
        append(...children) { children.forEach(child=>el.appendChild(child)); },
        prepend(...children) { children.forEach(child=>child.parentElement=el); el.children.unshift(...children); },
        replaceChildren(...children) { el.children=[]; el.innerHTML=''; el.textContent=''; el.append(...children); },
		insertAdjacentHTML(v, h) { el.innerHTML += h; },
		closest() { return null; },
		getBoundingClientRect() { return { x: 0, y: 0, width: 0, height: 0, top: 0, left: 0, right: 0, bottom: 0 }; },
		/* Tim con theo lop, doc thang tu innerHTML. Chi lam duoc bo chon
		   dang '.lop' hoac '.lop.lop2', du cho nhung cho trang nay dung.
		   Con tra ve duoc GIU LAI theo vi tri, de ma trang gan textContent
		   roi doc lai van thay. */
		querySelector(sel) {
			const ds = el.querySelectorAll(sel);
			return ds.length ? ds[0] : null;
		},
		querySelectorAll(sel) {
			/* Ho tro dang '.lop', '.lop.lop2', ten the, va danh sach ngan
			   cach bang dau phay. Du cho nhung cho trang nay dung. */
			const phan = String(sel).split(',').map(x => x.trim()).filter(Boolean);
			const the = el.innerHTML.match(/<[a-zA-Z][^>]*>/g) || [];
			const ra = [];
			let k = 0;
			the.forEach(t => {
				const tenThe = (t.match(/^<([a-zA-Z][\w-]*)/) || [, ''])[1].toLowerCase();
				const c = (t.match(/class="([^"]*)"/) || [, ''])[1].split(/\s+/);
				const khop = phan.some(pt => {
					if (pt.charAt(0) === '.') {
						const lop = pt.split('.').filter(Boolean);
						return lop.length && lop.every(l => c.indexOf(l) >= 0);
					}
					return pt.toLowerCase() === tenThe;
				});
				if (khop) {
					const khoa = ten + ' >> ' + sel + ' #' + k;
					k++;
					if (!kho.has(khoa)) kho.set(khoa, taoEl(khoa));
					const con = kho.get(khoa);
					con._the = t;
					ra.push(con);
				}
			});
			return ra;
		}
	};
	return el;
}

const setTimeoutThat = setTimeout;

const GHI = { troVao: null, keo: null, banh: [], goiMang: [], dangCho: [], daCho: 0,
	/* #367: kich ban dat GHI.traLoi = function(url, opt){ return {...} } de
	   may chu gia tra ve dung cau minh can (tra null thi dung cau mac dinh),
	   va doc GHI.chuyenTrang de biet trang da chuyen sang dau. */
	traLoi: null, chuyenTrang: [] };

/* Lay noi dung THAT trong the co id nay tu HTML cua trang, de phan tu gia lap
   khoi rong ruot. Can vi tgl() doc `nut.querySelector('.bx')`, ma o dau tich
   do nam san trong markup chu khong do JavaScript sinh ra. */
function ruotTheoId(id) {
	const re = new RegExp('<([a-zA-Z][\\w-]*)([^>]*\\sid="' + id + '")([^>]*)>');
	const m = re.exec(html);
	if (!m) return '';
	const ten = m[1];
	if (/\/>\s*$/.test(m[0])) return '';
	let i = m.index + m[0].length;
	const batDau = i;
	let sau = 1;
	const q = new RegExp('<(\\/?)' + ten + '\\b[^>]*>', 'g');
	q.lastIndex = i;
	let t;
	while ((t = q.exec(html))) {
		sau += t[1] ? -1 : 1;
		if (sau === 0) return html.slice(batDau, t.index);
	}
	return '';
}

function EL(sel) {
	if (!kho.has(sel)) {
		const el = taoEl(sel);
		if (sel.charAt(0) === '#' && sel.indexOf(' ') < 0) el.innerHTML = ruotTheoId(sel.slice(1));
		kho.set(sel, el);
	}
	return kho.get(sel);
}

const suKienTaiLieu = {};
const document = {
	querySelector: EL,
	querySelectorAll: sel => [EL(sel)],
	getElementById: id => EL('#' + id),
	createElement: t => taoEl('<' + t + '>'),
	addEventListener(ten, ham) { (suKienTaiLieu[ten] ||= []).push(ham); },
	dispatchEvent(e) { (suKienTaiLieu[e.type] || []).forEach(f => f(e)); },
	body: taoEl('body'),
	documentElement: taoEl('html'),
	head: taoEl('head')
};
document.body.style = {};
document.cookie = '';
document.getElementsByTagName = () => [];

/* ---------------- MANG GIA LAP ---------------- */
async function fetchGia(url, opt) {
	GHI.goiMang.push({ url: String(url), opt: opt || null });
	const rieng = GHI.traLoi ? GHI.traLoi(String(url), opt || null) : null;
	return {
		ok: true,
		status: 200,
		json: async () => (rieng || { message: { ok: true, total_fee: 30000, diem_lay: 'Bep Vagabond' } }),
		text: async () => '{}'
	};
}

const khoPhien = new Map();
/* Codex #450: tham so thu nam (tuy chon) la JSON {khoa: chuoi} nap san vao
   sessionStorage TRUOC khi ma trang chay, de dung dung canh tai lai trang
   (gio da cat tu lan truoc). Dat sau khi trang chay roi goi lai ham khoi
   phuc la ca kiem che loi, xem docs/bai-hoc-su-co.md. */
if (process.argv[5]) {
	for (const [k, v] of Object.entries(JSON.parse(process.argv[5]))) khoPhien.set(k, String(v));
}
const window = {
	location: { hash: '', pathname: '/banh', href: 'http://x/banh', replace() {}, search: '',
		assign(u) { GHI.chuyenTrang.push(String(u)); } },
	sessionStorage: {
		getItem: k => (khoPhien.has(k) ? khoPhien.get(k) : null),
		setItem: (k, v) => { khoPhien.set(k, String(v)); },
		removeItem: k => { khoPhien.delete(k); }
	},
	addEventListener() {},
	removeEventListener() {},
	scrollTo() {},
	matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }),
	history: { pushState() {}, replaceState() {}, back() {} },
	localStorage: { getItem: () => null, setItem() {}, removeItem() {} },
	innerWidth: 390,
	innerHeight: 844
};

const hopBoi = {
	console, JSON, Math, Number, String, Boolean, Array, Object, Set, Map, RegExp,
	Error, isNaN, isFinite, parseInt, parseFloat, encodeURIComponent, decodeURIComponent,
	Promise, Intl, TextEncoder, TextDecoder,
	Date: DateGia,
	document, window, fetch: fetchGia,
	navigator: { userAgent: 'gia lap', clipboard: { writeText: async () => {} } },
	localStorage: window.localStorage,
	sessionStorage: window.sessionStorage,
	location: window.location,
	history: window.history,
	/* Goi ngay chu khong doi, nhung NEU ham do la async thi giu lai loi hua de
	   kich ban con CHO duoc. Truoc day nuot mat loi hua: `quoteShip()` tra ve
	   ngay, con callback cua no van dang `await fetch(...)`, nen ca kiem doc
	   ket qua khi callback chua he chay toi `drawCo()`. Codex bat duoc dung
	   cho nay tren PR #213: ca kiem XANH ca tren ban main chua sua. */
	setTimeout: (f) => {
		if (typeof f !== 'function') return 0;
		const ra = f();
		if (ra && typeof ra.then === 'function') GHI.dangCho.push(ra);
		return 0;
	},
	clearTimeout() {},
	setInterval: () => 0,
	clearInterval() {},
	requestAnimationFrame: (f) => { f(); return 0; },
	alert() {}, confirm: () => true,
	EL,
	GHI,
	RA: (o) => { console.log(JSON.stringify(o)); },
	/* Cho cho het phan bat dong bo dang treo, roi TRA VE SO callback da cho.
	   Tra ve so de kich ban khang dinh duoc la minh that su co cho mot cai gi
	   do, chu khong phai goi cho vui roi doc ket qua cu. */
	CHO_XONG: async () => {
		let dem = 0;
		for (let vong = 0; vong < 50 && GHI.dangCho.length; vong++) {
			const ds = GHI.dangCho.splice(0, GHI.dangCho.length);
			dem += ds.length;
			await Promise.all(ds);
			/* Chay het vi mo tac vu con lai, phong khi callback vua xong lai
			   dat tiep mot callback nua. */
			await new Promise((x) => setTimeoutThat(x, 0));
		}
		GHI.daCho += dem;
		return dem;
	},
	DAT: (iso) => { hienTai = new DateThat(iso).getTime(); },
	TUA: (phut) => { hienTai = hienTai + Number(phut) * 60000; }
};
hopBoi.globalThis = hopBoi;
hopBoi.self = hopBoi;

const boi = vm.createContext(hopBoi);
vm.runInContext(ma, boi, { filename: 'banh.html' });

/* Boc kich ban trong mot ham async de no dung duoc `await CHO_XONG()`. Kich
   ban dong bo van chay y nguyen, chi khac la bay gio cho nao can doi phan bat
   dong bo thi doi duoc. */
const ketQua = vm.runInContext(
	'(async () => {\n' + kichBan + '\n})()', boi, { filename: 'kich-ban' });
if (ketQua && typeof ketQua.then === 'function') {
	ketQua.catch((e) => {
		console.error(e && e.stack ? e.stack : String(e));
		process.exit(1);
	});
}
