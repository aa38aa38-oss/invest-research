/**
 * 持股追蹤：每日自動抓取預估 EPS、月營收、股價資料
 * 搭配 Google 試算表「持股追蹤：預估EPS與月營收」使用。
 *
 * 資料來源（依優先順序）
 *   台股月營收      公開資訊觀測站「每月營業收入彙總表」（mopsov.twse.com.tw），一頁含全部上市或上櫃公司，
 *                  同時有當月與去年同月，所以抓 27 個月份頁面就有 39 個月的歷史；已抓過的月份不重抓。
 *                  失敗時改用證交所／櫃買中心 OpenAPI（只有最新一個月）。
 *   台股預估 EPS    鉅亨網轉載的 FactSet 共識預估
 *   台股股價        Yahoo Finance 還原收盤價；失敗時改用 FinMind 收盤價＋除權息資料自行還原
 *   美股預估 EPS    Nasdaq.com（Zacks 共識）→ StockAnalysis.com（S&P Global 共識）→ Alpha Vantage（需金鑰）
 *
 * 選單「持股資料」：立即更新、開啟／關閉每日自動更新、設定 API 金鑰
 */

const TZ = 'Asia/Taipei';
const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36';
const FM = 'https://api.finmindtrade.com/api/v4/data';
const MOPS = 'https://mopsov.twse.com.tw/nas/t21/';
const N = {
  twHold: '台股持股', usHold: '美股持股', cfg: '設定',
  twRev: '台股月營收', twEps: '台股EPS紀錄', twPx: '台股股價',
  usEps: '美股EPS紀錄', log: '執行紀錄'
};
const MAX_STOCKS = 30;
const REV_MONTHS = 39;          // 營收計算表需要的月數（當月往回 38 個月）
const MAX_MOPS_PAGES = 30;      // 每次最多補抓幾個月份（每個月份 4 個頁面）
const TIME_LIMIT_MS = 330000;   // Apps Script 單次最多 6 分鐘，留一點緩衝

let START_ = Date.now();
let CUR_ = null;

/* ---------------- 選單 ---------------- */

function onOpen() {
  SpreadsheetApp.getUi().createMenu('持股資料')
    .addItem('立即更新全部', 'updateAll')
    .addItem('只更新台股', 'updateTW')
    .addItem('只更新美股', 'updateUS')
    .addSeparator()
    .addItem('開啟每日自動更新', 'installTrigger')
    .addItem('關閉每日自動更新', 'removeTriggers')
    .addSeparator()
    .addItem('設定 API 金鑰', 'setKeys')
    .addItem('重新試探美股來源', 'resetSources')
    .addToUi();
}

function updateAll() {
  START_ = Date.now();
  run_('台股', runTW_);
  if (elapsed_() > 200000) {
    log_('美股', '', ['台股花了 ' + Math.round(elapsed_() / 1000) + ' 秒，為避免超過 6 分鐘上限，這次先不跑美股。請再按「只更新美股」。']);
    toast_('台股完成；美股請再按一次「只更新美股」。');
    return;
  }
  run_('美股', runUS_);
}
function updateTW() { START_ = Date.now(); run_('台股', runTW_); }
function updateUS() { START_ = Date.now(); run_('美股', runUS_); }

/** 排程呼叫的函式：台股、美股分開跑，各自有 6 分鐘 */
function dailyTW() { updateTW(); }
function dailyUS() { updateUS(); }
/** 舊版排程名稱，保留相容 */
function dailyUpdate() { updateAll(); }

function installTrigger() {
  removeTriggers_();
  let h = Number(cfg_('每日更新時間', 7));
  if (!(h >= 0 && h <= 23)) h = 7;
  ScriptApp.newTrigger('dailyTW').timeBased().everyDays(1).atHour(h).inTimezone(TZ).create();
  ScriptApp.newTrigger('dailyUS').timeBased().everyDays(1).atHour(h).inTimezone(TZ).create();
  toast_('已開啟每日自動更新：每天台北時間 ' + h + ':00～' + (h + 1) + ':00 之間，台股、美股各跑一次。');
}

function removeTriggers() {
  removeTriggers_();
  toast_('已關閉每日自動更新。');
}

function removeTriggers_() {
  ScriptApp.getProjectTriggers().forEach(function (t) {
    if (['dailyUpdate', 'dailyTW', 'dailyUS'].indexOf(t.getHandlerFunction()) >= 0) ScriptApp.deleteTrigger(t);
  });
}

function setKeys() {
  const ui = SpreadsheetApp.getUi();
  const p = PropertiesService.getScriptProperties();
  const a = ui.prompt('FinMind token（選填）',
    '只用在台股股價的備援（Yahoo 抓不到時）。沒有 token 時，Google 伺服器共用的 IP 常被 FinMind 擋下。\n到 finmindtrade.com 免費註冊，登入後在「使用者資訊」複製 token。\n留空按確定代表不變更；輸入「清除」代表刪除。', ui.ButtonSet.OK_CANCEL);
  if (a.getSelectedButton() === ui.Button.OK) saveKey_(p, 'FINMIND_TOKEN', a.getResponseText());
  const b = ui.prompt('Alpha Vantage 金鑰（選填）',
    '美股的最後一道備援。到 alphavantage.co 免費申請，每天限 25 次。\n留空按確定代表不變更；輸入「清除」代表刪除。', ui.ButtonSet.OK_CANCEL);
  if (b.getSelectedButton() === ui.Button.OK) saveKey_(p, 'ALPHAVANTAGE_KEY', b.getResponseText());
  toast_('金鑰設定完成（存在程式的私人設定裡，不會出現在試算表上）。');
}

function saveKey_(p, name, v) {
  v = String(v || '').trim();
  if (v === '清除') p.deleteProperty(name);
  else if (v) p.setProperty(name, v);
}

/** 執行一段更新：先寫一列「執行中」，結束後改成結果；如果被 6 分鐘上限中斷，那列會停在「執行中」 */
function run_(scope, fn) {
  // Google 的「執行鎖」偶爾會因內部儲存逾時（DEADLINE_EXCEEDED）而出錯；出錯時不中斷，直接照常執行
  let lock = null, lockNote = '';
  try {
    lock = scope === '台股' ? LockService.getScriptLock() : LockService.getDocumentLock();
    if (!lock.tryLock(10000)) { toast_(scope + '上一次更新還在執行，請稍後再試。'); return; }
  } catch (e) {
    lock = null;
    lockNote = '（Google 執行鎖暫時出錯，已略過照常執行：' + String(e && e.message || e).slice(0, 80) + '）';
  }
  let row = null;
  try {
    row = log_(scope, '', ['執行中…（如果一直停在這裡，代表超過 Apps Script 6 分鐘上限被中斷）']);
    CUR_ = { scope: scope, row: row };
    const r = fn();
    if (lockNote) r.msgs.push(lockNote);
    log_(scope, r.n, r.msgs, row);
  } catch (e) {
    log_(scope, '', ['程式錯誤：' + (e && e.stack || e)], row);
  } finally {
    CUR_ = null;
    if (lock) { try { lock.releaseLock(); } catch (e) { /* 鎖會在執行結束時自動釋放 */ } }
  }
  toast_(scope + '更新完成，結果見「執行紀錄」。');
}

/** 把目前進度寫進「執行中」那一列，被中斷時看得出卡在哪一步 */
function progress_(text) {
  if (!CUR_) return;
  log_(CUR_.scope, '', ['執行中…目前：' + text + '（已 ' + Math.round(elapsed_() / 1000) + ' 秒；如果一直停在這裡，代表超過 6 分鐘上限被中斷）'], CUR_.row);
}

/* ---------------- 台股 ---------------- */

function runTW_() {
  const codes = codes_(N.twHold);
  const msgs = [];
  if (!codes.length) return { n: 0, msgs: ['台股持股沒有代號，略過。'] };
  const T = today_();
  const stamp = nowStr_();
  const info = {};   // code -> { name, market: 'sii'|'otc' }

  // 1. 月營收（公開資訊觀測站），順便取得名稱與上市／上櫃別
  progress_('抓月營收…');
  const rev = mopsRevenue_(codes, T, stamp, info, msgs);
  // 公開資訊觀測站完全抓不到時，用 OpenAPI 補最新一個月
  const noRev = codes.filter(function (c) { return !rev.gotLatest[c]; });
  if (noRev.length) openApiRevenue_(noRev, stamp, info, msgs).forEach(function (r) { rev.rows.push(r); });
  upsertRevenue_(rev.rows);
  writeNames_(N.twHold, info);

  // 2. 預估 EPS（鉅亨網 FactSet 共識）
  progress_('抓預估 EPS…');
  const epsRes = fetchAll_(codes.map(function (c) {
    return 'https://marketinfo.api.cnyes.com/mi/api/v1/financialIndicator/estimateProfit/TWS:' + encodeURIComponent(c) + ':STOCK?type=eps';
  }), { 'User-Agent': UA }, { json: true });
  const epsRows = [];
  codes.forEach(function (c, i) {
    const r = epsRes[i];
    if (!r.ok || !r.data || !Array.isArray(r.data.data)) {
      msgs.push(c + ' 預估EPS：' + (r.ok ? '沒有資料（可能沒有分析師追蹤）' : r.err));
      return;
    }
    const byYear = {};
    r.data.data.forEach(function (x) { byYear[x.financialYear] = x; });
    let got = 0;
    [[T.y, '今年'], [T.y + 1, '明年'], [T.y + 2, '後年']].forEach(function (pair) {
      const x = byYear[pair[0]];
      if (!x) return;
      got++;
      epsRows.push([T.serial, c, nameOf_(info, c), pair[0], pair[1],
        num_(x.feMedian), num_(x.feMean), num_(x.feHigh), num_(x.feLow),
        num_(x.numEst), num_(x.feUp), num_(x.feDown),
        x.rateDate ? serialFromStr_(x.rateDate) : '',
        '鉅亨網轉載 FactSet 共識預估',
        'FactSet 彙整 ' + (x.numEst || '?') + ' 位分析師的預估，主要值為中位數；FactSet 不公布個別券商']);
    });
    if (!got) msgs.push(c + ' 預估EPS：沒有今年到後年的預估（可能沒有分析師追蹤）');
  });
  upsertDailyLog_(N.twEps, epsRows, T.serial);

  // 3. 股價（26 週還原漲幅）
  progress_('抓股價…');
  const px = twPrices_(codes, T, info, msgs);
  const pxRows = codes.map(function (c) {
    const p = px[c] || {};
    return [c, nameOf_(info, c), p.lastDate || '', p.lastClose || '', p.baseDate || '', p.baseClose || '', p.factor || '',
      p.src || '抓取失敗', stamp];
  });
  writeSnapshot_(N.twPx, pxRows, 9);

  return { n: codes.length, msgs: msgs };
}

/**
 * 公開資訊觀測站每月營收彙總表。每個月份抓 4 頁：上市／上櫃 × 國內／國外（KY）公司。
 * 每頁有「當月營收」與「去年當月營收」，所以抓第 k 個月也同時得到第 k+12 個月。
 * 最近兩個月每天都重抓（月初會陸續公布、偶有更正）；更早的月份只補缺的，抓過就記下來不再抓。
 */
function mopsRevenue_(codes, T, stamp, info, msgs) {
  const have = existingRevenue_();              // code -> {serial: true}
  const checked = {};                           // code -> {serial: true} 已查過（含查無資料）
  codes.forEach(function (c) {
    checked[c] = {};
    (prop_('REVCHK_' + c) || '').split(',').forEach(function (s) { if (s) checked[c][s] = true; });
  });
  const monthOf = function (k) { const d = new Date(Date.UTC(T.y, T.m - 1 - k, 1)); return { y: d.getUTCFullYear(), m: d.getUTCMonth() + 1 }; };
  const serOf = function (k) { const p = monthOf(k); return serial_(p.y, p.m, 1); };
  const needs = function (k) {
    const s = serOf(k);
    return codes.some(function (c) { return !(have[c] && have[c][s]) && !checked[c][s]; });
  };

  // 決定要抓哪些月份
  const pages = [1, 2];
  const covered = {};   // 第 1、2 月頁面的去年同月欄不一定有（公司還沒公布當月），所以 13、14 月也照常判斷要不要抓
  for (let k = 3; k <= REV_MONTHS && pages.length < MAX_MOPS_PAGES; k++) {
    if (covered[k] || !needs(k)) continue;
    pages.push(k);
    covered[k] = true; covered[k + 12] = true;
  }

  const files = [];
  pages.forEach(function (k) {
    const p = monthOf(k);
    ['sii', 'otc'].forEach(function (mk) {
      [0, 1].forEach(function (f) {
        files.push({ k: k, mk: mk, url: MOPS + mk + '/t21sc03_' + (p.y - 1911) + '_' + p.m + '_' + f + '.html' });
      });
    });
  });
  const res = fetchAll_(files.map(function (f) { return f.url; }), { 'User-Agent': UA }, { charset: 'Big5' });

  const want = {}; codes.forEach(function (c) { want[c] = true; });
  const direct = {};     // code|serial -> value（當月欄）
  const lastYear = {};   // code|serial -> value（去年同月欄）
  const okPages = {};    // k -> 抓到的檔案數
  const seen = {};       // code|k -> 這檔有出現在第 k 個月的頁面
  let failCount = 0, firstErr = '';
  files.forEach(function (f, i) {
    const r = res[i];
    if (!r.ok) { failCount++; firstErr = firstErr || r.err; return; }
    okPages[f.k] = (okPages[f.k] || 0) + 1;
    const re = /<td align=center>\s*([0-9A-Z]{4,6})\s*<\/td>\s*<td align=left>([^<]*)<\/td>\s*<td nowrap>\s*([-\d,.]+)\s*<\/td>\s*<td nowrap>\s*([-\d,.]+)\s*<\/td>\s*<td nowrap>\s*([-\d,.]+)\s*<\/td>/g;
    let m;
    while ((m = re.exec(r.text)) !== null) {
      const c = m[1];
      if (!want[c]) continue;
      if (!info[c]) info[c] = { name: m[2].trim(), market: f.mk };
      seen[c + '|' + f.k] = true;
      const cur = toNum_(m[3]), ly = toNum_(m[5]);
      if (cur !== '') direct[c + '|' + serOf(f.k)] = cur;
      if (ly !== '') lastYear[c + '|' + serOf(f.k + 12)] = ly;
    }
  });
  if (failCount) msgs.push('公開資訊觀測站：' + failCount + '/' + files.length + ' 個頁面抓取失敗（' + firstErr + '）');

  const rows = [];
  const gotLatest = {};
  codes.forEach(function (c) {
    const done = checked[c];
    pages.forEach(function (k) {
      if (okPages[k] !== 4) return;           // 這個月份沒抓齊，不記為已查過
      [k, k + 12].forEach(function (kk) {
        if (kk > REV_MONTHS) return;
        const s = serOf(kk), key = c + '|' + s;
        const v = direct[key] !== undefined ? direct[key] : lastYear[key];
        if (v !== undefined) {
          rows.push([c, s, v, '公開資訊觀測站 每月營收彙總表', stamp]);
          gotLatest[c] = true;
        }
        // 最近兩個月不記，每天都重抓；去年同月欄只有這檔出現在該頁時才算查過
        if (kk > 2 && (kk === k || seen[c + '|' + k])) done[s] = true;
      });
    });
    const keep = Object.keys(done).filter(function (s) { return Number(s) >= serOf(REV_MONTHS); });
    setProp_('REVCHK_' + c, keep.join(','));
    if (!info[c] && okPages[1] === 4) msgs.push(c + ' 月營收：公開資訊觀測站上市／上櫃名單查無此代號（興櫃或代號有誤？）');
  });
  const backfill = pages.filter(function (k) { return k > 2; }).length;
  if (backfill) msgs.push('補抓歷史月營收：' + backfill + ' 個月份頁面（只有第一次或新增股票時會補）');
  return { rows: rows, gotLatest: gotLatest };
}

function existingRevenue_() {
  const s = sh_(N.twRev);
  const last = s.getLastRow();
  const have = {};
  if (last < 2) return have;
  s.getRange(2, 1, last - 1, 3).getValues().forEach(function (r) {
    if (r[0] === '' || r[2] === '') return;
    const c = String(r[0]);
    (have[c] = have[c] || {})[toSerial_(r[1])] = true;
  });
  return have;
}

/** 證交所（上市）與櫃買中心（上櫃）OpenAPI：只有最新一個月 */
function openApiRevenue_(codes, stamp, info, msgs) {
  const res = fetchAll_([
    'https://openapi.twse.com.tw/v1/opendata/t187ap05_L',
    'https://www.tpex.org.tw/openapi/v1/mopsfin_t187ap05_O'
  ], { 'User-Agent': UA, 'Accept': 'application/json' }, { json: true });
  const map = {};
  res.forEach(function (r, k) {
    if (!r.ok || !Array.isArray(r.data)) { msgs.push((k ? '櫃買中心' : '證交所') + ' OpenAPI 月營收：' + (r.err || '格式不符')); return; }
    r.data.forEach(function (x) { map[String(x['公司代號']).trim()] = { x: x, mk: k ? 'otc' : 'sii', src: k ? '櫃買中心 OpenAPI' : '證交所 OpenAPI' }; });
  });
  const out = [];
  codes.forEach(function (c) {
    const hit = map[c];
    if (!hit) { msgs.push(c + ' 月營收：公開資訊觀測站與 OpenAPI 都查不到'); return; }
    const x = hit.x;
    if (!info[c]) info[c] = { name: String(x['公司名稱'] || '').trim(), market: hit.mk };
    const ym = String(x['資料年月']);
    const y = parseInt(ym.slice(0, -2), 10) + 1911, m = parseInt(ym.slice(-2), 10);
    const v = Number(x['營業收入-當月營收']);
    if (!(y > 2000 && m >= 1 && m <= 12 && isFinite(v))) { msgs.push(c + ' 月營收（OpenAPI）：格式無法辨識'); return; }
    out.push([c, serial_(y, m, 1), v, hit.src, stamp]);
    msgs.push(c + ' 月營收改用 OpenAPI 補上 ' + y + '-' + m + '（只有最新一個月）');
  });
  return out;
}

/** 股價：先用 Yahoo 還原收盤價，失敗的再用 FinMind 收盤價＋除權息自行還原 */
function twPrices_(codes, T, info, msgs) {
  const out = {};
  const yRes = fetchAll_(codes.map(function (c) {
    const sfx = info[c] && info[c].market === 'otc' ? '.TWO' : '.TW';
    return 'https://query1.finance.yahoo.com/v8/finance/chart/' + encodeURIComponent(c + sfx) + '?range=1y&interval=1d';
  }), { 'User-Agent': UA, 'Accept': 'application/json' }, { json: true });
  const failed = [];
  codes.forEach(function (c, i) {
    try {
      const r = yRes[i];
      if (!r.ok) throw new Error(r.err);
      const q = r.data.chart.result[0];
      const ts = q.timestamp || [], cl = q.indicators.quote[0].close || [], adj = (q.indicators.adjclose && q.indicators.adjclose[0].adjclose) || [];
      const pts = [];
      ts.forEach(function (t, j) {
        if (cl[j] > 0 && adj[j] > 0) pts.push({ date: Utilities.formatDate(new Date(t * 1000), TZ, 'yyyy-MM-dd'), close: cl[j], adj: adj[j] });
      });
      const p = pickBase_(pts);
      out[c] = {
        lastDate: serialFromStr_(p.last.date), lastClose: round_(p.last.close, 2),
        baseDate: serialFromStr_(p.base.date), baseClose: round_(p.base.close, 2),
        factor: (p.last.adj / p.base.adj) * (p.base.close / p.last.close), src: 'Yahoo Finance（還原股價）'
      };
    } catch (e) { failed.push(c); }
  });
  if (!failed.length) return out;

  const fm = finmind_(failed.reduce(function (a, c) {
    const id = encodeURIComponent(c), st = shiftDays_(T, -210);
    a.push('dataset=TaiwanStockPrice&data_id=' + id + '&start_date=' + st);
    a.push('dataset=TaiwanStockDividendResult&data_id=' + id + '&start_date=' + st);
    return a;
  }, []));
  failed.forEach(function (c, i) {
    const P = fm[2 * i], D = fm[2 * i + 1];
    try {
      if (!P.ok) throw new Error(P.err);
      const pts = (P.data.data || []).filter(function (x) { return x.close > 0; })
        .sort(function (a, b) { return a.date < b.date ? -1 : 1; });
      const p = pickBase_(pts);
      let f = 1;
      if (D.ok && Array.isArray(D.data.data)) {
        D.data.data.forEach(function (d) {
          if (d.date > p.base.date && d.date <= p.last.date && d.before_price > 0 && d.after_price > 0) f *= d.before_price / d.after_price;
        });
      } else msgs.push(c + ' 除權息資料：' + D.err + '（漲幅未還原）');
      out[c] = {
        lastDate: serialFromStr_(p.last.date), lastClose: p.last.close,
        baseDate: serialFromStr_(p.base.date), baseClose: p.base.close, factor: f, src: 'FinMind（股價）'
      };
    } catch (e) { msgs.push(c + ' 股價：Yahoo 與 FinMind 都抓不到（' + e.message + '）'); }
  });
  return out;
}

/** 從依日期排序的股價中，找最新一天與 26 週（182 天）前最後一個交易日 */
function pickBase_(pts) {
  if (!pts.length) throw new Error('沒有股價資料');
  const last = pts[pts.length - 1];
  const target = shiftDays_(parse_(last.date), -182);
  let base = null;
  pts.forEach(function (x) { if (x.date <= target) base = x; });
  if (!base) throw new Error('股價資料不足 26 週');
  return { last: last, base: base };
}

/** 呼叫 FinMind；一旦遇到次數上限或封鎖，就不再呼叫剩下的，避免越擋越久 */
function finmind_(queries) {
  const h = { 'User-Agent': UA };
  const t = prop_('FINMIND_TOKEN');
  if (t) h['Authorization'] = 'Bearer ' + t;
  const out = [];
  let blocked = '';
  for (let i = 0; i < queries.length; i += 6) {
    const part = queries.slice(i, i + 6);
    if (blocked) { part.forEach(function () { out.push({ ok: false, err: blocked }); }); continue; }
    fetchAll_(part.map(function (q) { return FM + '?' + q; }), h, { json: true }).forEach(function (r) {
      if (!r.ok && (r.code === 402 || r.code === 403)) blocked = 'FinMind ' + (r.code === 402 ? '已達次數上限' : '暫時封鎖此 IP');
      out.push(r);
    });
  }
  return out;
}

/* ---------------- 美股 ---------------- */

function runUS_() {
  const codes = codes_(N.usHold);
  const msgs = [];
  if (!codes.length) return { n: 0, msgs: ['美股持股沒有代號，略過。'] };
  const T = today_();
  const H = {
    'User-Agent': UA, 'Accept': 'application/json, text/plain, */*',
    'Accept-Language': 'en-US,en;q=0.9', 'Origin': 'https://www.nasdaq.com', 'Referer': 'https://www.nasdaq.com/'
  };
  const SAH = { 'User-Agent': UA, 'Accept': 'text/html' };
  const nasdaqUrl = function (c) { return 'https://api.nasdaq.com/api/analyst/' + encodeURIComponent(c) + '/earnings-forecast'; };
  const saUrl = function (c) { return 'https://stockanalysis.com/stocks/' + encodeURIComponent(c.toLowerCase()) + '/forecast/'; };
  const labels = ['本會計年度', '下一會計年度', '再下一會計年度', '第四個會計年度'];
  const names = existingNames_(N.usHold);
  const rows = [];
  const pending = {};
  codes.forEach(function (c) { pending[c] = []; });

  // 1. Nasdaq（Zacks 共識）：先用第一檔試探，連不上就整批跳過，並暫停使用 7 天
  progress_('試探 Nasdaq…');
  const fRes = probeThenFetch_('NASDAQ', 'Nasdaq', codes.map(nasdaqUrl), H, { json: true }, T, msgs);
  if (fRes) {
    codes.forEach(function (c, i) {
      const r = fRes[i];
      const yr = r.ok && r.data && r.data.data && r.data.data.yearlyForecast && r.data.data.yearlyForecast.rows;
      if (!yr || !yr.length) { pending[c].push('Nasdaq ' + (r.ok ? '沒有年度預估' : r.err)); return; }
      yr.slice(0, 4).forEach(function (x, k) {
        const fe = String(x.fiscalEnd || '');
        const y = parseInt(fe.slice(-4), 10);
        if (!y) return;
        rows.push([T.serial, c, '', y, labels[k],
          num_(x.consensusEPSForecast), '', num_(x.highEPSForecast), num_(x.lowEPSForecast),
          num_(x.noOfEstimates), num_(x.up), num_(x.down), '',
          'Nasdaq.com（Zacks 共識預估）', fe]);
      });
      delete pending[c];
    });
    // 名稱：只抓還沒有名稱的
    const noName = codes.filter(function (c) { return !names[c]; });
    if (noName.length && elapsed_() < 200000) {
      const iRes = fetchAll_(noName.map(function (c) { return 'https://api.nasdaq.com/api/quote/' + encodeURIComponent(c) + '/info?assetclass=stocks'; }), H, { json: true });
      noName.forEach(function (c, i) {
        const d = iRes[i].ok && iRes[i].data && iRes[i].data.data;
        if (d && d.companyName) names[c] = d.companyName;
      });
    }
  } else {
    codes.forEach(function (c) { pending[c].push('Nasdaq 連不上'); });
  }

  // 2. StockAnalysis.com（S&P Global 共識）：Nasdaq 抓不到的才用，一樣先試探
  let left = Object.keys(pending);
  if (left.length && elapsed_() < 240000) {
    progress_('試探 StockAnalysis…');
    const sRes = probeThenFetch_('STOCKANALYSIS', 'StockAnalysis', left.map(saUrl), SAH, {}, T, msgs);
    if (sRes) {
      left.forEach(function (c, i) {
        const r = sRes[i];
        const sa = r.ok ? parseStockAnalysis_(r.text) : null;
        if (!sa) { pending[c].push('StockAnalysis ' + (r.ok ? '頁面格式不符' : r.err)); return; }
        if (sa.name && !names[c]) names[c] = sa.name;
        sa.rows.forEach(function (x, k) {
          rows.push([T.serial, c, '', x.y, labels[k], x.eps, '', '', '', x.n, '', '', '',
            'StockAnalysis.com（S&P Global 共識預估）', x.end]);
        });
        delete pending[c];
      });
    } else {
      left.forEach(function (c) { pending[c].push('StockAnalysis 連不上'); });
    }
  }

  // 3. Alpha Vantage（需金鑰，免費每天 25 次）
  left = Object.keys(pending);
  const avKey = prop_('ALPHAVANTAGE_KEY');
  if (left.length && avKey) progress_('改用 Alpha Vantage…');
  const noKey = [];
  left.forEach(function (c) {
    if (!avKey) { noKey.push(c); return; }
    if (elapsed_() > 280000) { msgs.push(c + ' 預估EPS 抓不到：時間不夠，下次再補'); return; }
    const av = alphaVantage_(c, avKey, T);
    if (av.err) { msgs.push(c + ' 預估EPS 抓不到：' + pending[c].join('；') + '；Alpha Vantage ' + av.err); return; }
    av.rows.forEach(function (x, k) {
      rows.push([T.serial, c, '', x.y, labels[k], x.avg, x.avg, x.high, x.low, x.n, x.up, x.down, '',
        'Alpha Vantage（共識預估）', x.end]);
    });
  });
  if (noKey.length) {
    msgs.push(noKey.length + ' 檔預估EPS 抓不到（' + noKey.join('、') + '）：' + pending[noKey[0]].join('；') +
      '。請到 alphavantage.co 免費申請金鑰，在選單「設定 API 金鑰」填入當備援');
  }

  rows.forEach(function (r) { r[2] = names[r[1]] || ''; });
  writeNames_(N.usHold, Object.keys(names).reduce(function (o, c) { o[c] = { name: names[c] }; return o; }, {}));
  upsertDailyLog_(N.usEps, rows, T.serial);
  const used = {};
  rows.forEach(function (r) { used[r[13]] = (used[r[13]] || {}); used[r[13]][r[1]] = true; });
  msgs.unshift('來源：' + (Object.keys(used).map(function (k) { return k + ' ' + Object.keys(used[k]).length + ' 檔'; }).join('、') || '全部失敗'));
  return { n: codes.length, msgs: msgs };
}

/**
 * 先用第一個網址試探來源；連不上（逾時、被擋、伺服器錯誤）就回傳 null，並記下 7 天內不再使用，
 * 避免一個不回應的網站把 6 分鐘執行時間耗光。試探成功才抓其餘網址。
 */
function probeThenFetch_(key, label, urls, headers, opts, T, msgs) {
  const until = Number(prop_('BAD_' + key) || 0);
  if (until > T.serial) {
    msgs.push(label + ' 先前從 Google 伺服器連不上，暫停使用到 ' + dateStr_(until) + '（可在選單「重新試探美股來源」提早恢復）');
    return null;
  }
  const t0 = Date.now();
  const first = fetchAll_([urls[0]], headers, opts)[0];
  const sec = Math.round((Date.now() - t0) / 1000);
  if (!first.ok && (!first.code || first.code === 403 || first.code === 429 || first.code >= 500)) {
    setProp_('BAD_' + key, String(T.serial + 7));
    msgs.push(label + ' 從 Google 伺服器連不上（' + first.err + '，等了 ' + sec + ' 秒），7 天內先不用');
    return null;
  }
  if (until) setProp_('BAD_' + key, null);
  return [first].concat(urls.length > 1 ? fetchAll_(urls.slice(1), headers, opts) : []);
}

/** 清除「暫停使用」的紀錄，下次更新會重新試探 Nasdaq 與 StockAnalysis */
function resetSources() {
  const p = PropertiesService.getScriptProperties();
  p.deleteProperty('BAD_NASDAQ');
  p.deleteProperty('BAD_STOCKANALYSIS');
  toast_('已清除，下次更新美股會重新試探 Nasdaq 與 StockAnalysis。');
}

/** 從 StockAnalysis 預估頁取出本年度與下年度 EPS 共識 */
function parseStockAnalysis_(html) {
  const st = /epsNext:\{last:([-\d.e]+|null),this:([-\d.e]+|null)[^}]*\},epsThis:\{last:([-\d.e]+|null),this:([-\d.e]+|null)/.exec(html);
  const dates = /annual:\{[^]*?dates:\[([^\]]*)\]/.exec(html);
  const ld = /lastDate:(\d+)/.exec(html);
  if (!st || !dates || !ld) return null;
  const ds = dates[1].split(',').map(function (s) { return s.replace(/"/g, ''); });
  const an = /analysts:\[([^\]]*)\]/.exec(html);
  const cnt = an ? an[1].split(',') : [];
  const L = Number(ld[1]);
  const out = [];
  [[st[4], L + 1], [st[2], L + 2]].forEach(function (p) {
    const eps = num_(p[0] === 'null' ? '' : p[0]);
    const end = ds[p[1]];
    if (eps === '' || !end) return;
    const n = num_((cnt[p[1]] || '').replace(/"/g, ''));
    out.push({ y: parseInt(end.slice(0, 4), 10), end: end, eps: round_(eps, 4), n: n });
  });
  const nm = /<title>([^<(]+)\(/.exec(html);
  return out.length ? { rows: out, name: nm ? nm[1].replace(/&amp;/g, '&').trim() : '' } : null;
}

function alphaVantage_(c, key, T) {
  Utilities.sleep(1200);
  const r = fetchAll_(['https://www.alphavantage.co/query?function=EARNINGS_ESTIMATES&symbol=' + encodeURIComponent(c) + '&apikey=' + encodeURIComponent(key)], { 'User-Agent': UA }, { json: true })[0];
  if (!r.ok) return { err: r.err };
  if (!r.data || !Array.isArray(r.data.estimates)) return { err: JSON.stringify(r.data || {}).slice(0, 150) };
  const out = r.data.estimates
    .filter(function (e) { return e.horizon === 'fiscal year' && e.date >= T.str; })
    .sort(function (a, b) { return a.date < b.date ? -1 : 1; })
    .slice(0, 4)
    .map(function (e) {
      return {
        y: parseInt(e.date.slice(0, 4), 10), end: e.date,
        avg: num_(e.eps_estimate_average), high: num_(e.eps_estimate_high), low: num_(e.eps_estimate_low),
        n: num_(e.eps_estimate_analyst_count),
        up: num_(e.eps_estimate_revision_up_trailing_30_days), down: num_(e.eps_estimate_revision_down_trailing_30_days)
      };
    });
  return out.length ? { rows: out } : { err: '沒有年度預估' };
}

/* ---------------- 寫入試算表 ---------------- */

/** 月營收：同一檔同一月份只留一筆，新資料覆蓋舊資料 */
function upsertRevenue_(rows) {
  if (!rows.length) return;
  const s = sh_(N.twRev);
  const last = s.getLastRow();
  const map = {};
  if (last >= 2) {
    s.getRange(2, 1, last - 1, 5).getValues().forEach(function (r) {
      if (r[0] === '') return;
      const k = String(r[0]) + '|' + toSerial_(r[1]);
      map[k] = [String(r[0]), toSerial_(r[1]), r[2], r[3], r[4]];
    });
  }
  rows.forEach(function (r) { map[r[0] + '|' + r[1]] = r; });
  const all = Object.keys(map).map(function (k) { return map[k]; })
    .sort(function (a, b) { return a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : b[1] - a[1]; });
  ensureRows_(s, all.length + 1);
  s.getRange(2, 1, all.length, 1).setNumberFormat('@');
  if (last >= 2) s.getRange(2, 1, last - 1, 5).clearContent();
  s.getRange(2, 1, all.length, 5).setValues(all);
}

/** 每日紀錄：同一天、同一檔、同一年度只留一筆（重跑會覆蓋當天那筆） */
function upsertDailyLog_(name, rows, todaySerial) {
  if (!rows.length) return;
  const s = sh_(name);
  const W = rows[0].length;
  const last = s.getLastRow();
  const idx = {};
  if (last >= 2) {
    const n = Math.min(last - 1, 600);
    const start = last - n + 1;
    s.getRange(start, 1, n, 4).getValues().forEach(function (r, j) {
      if (toSerial_(r[0]) === todaySerial) idx[String(r[1]) + '|' + r[3]] = start + j;
    });
  }
  const append = [];
  rows.forEach(function (r) {
    const k = r[1] + '|' + r[3];
    if (idx[k]) s.getRange(idx[k], 1, 1, W).setValues([r]);
    else append.push(r);
  });
  if (append.length) {
    const st = s.getLastRow() + 1;
    ensureRows_(s, st + append.length - 1);
    s.getRange(st, 2, append.length, 1).setNumberFormat('@');
    s.getRange(st, 1, append.length, W).setValues(append);
  }
}

/** 快照表：整張覆蓋成目前持股 */
function writeSnapshot_(name, rows, W) {
  const s = sh_(name);
  const last = s.getLastRow();
  if (last >= 2) s.getRange(2, 1, last - 1, W).clearContent();
  if (!rows.length) return;
  ensureRows_(s, rows.length + 1);
  s.getRange(2, 1, rows.length, 1).setNumberFormat('@');
  s.getRange(2, 1, rows.length, W).setValues(rows);
}

/** 把抓到的名稱寫回持股表 B 欄（抓不到的不動） */
function writeNames_(name, info) {
  const s = sh_(name);
  const last = Math.min(s.getLastRow(), MAX_STOCKS + 1);
  if (last < 2) return;
  const v = s.getRange(2, 1, last - 1, 2).getDisplayValues();
  const out = v.map(function (r) {
    const c = String(r[0]).trim().toUpperCase();
    return [(info[c] && info[c].name) || (c ? r[1] : '')];
  });
  s.getRange(2, 2, out.length, 1).setValues(out);
}

function existingNames_(name) {
  const s = sh_(name);
  const last = Math.min(s.getLastRow(), MAX_STOCKS + 1);
  const out = {};
  if (last < 2) return out;
  s.getRange(2, 1, last - 1, 2).getDisplayValues().forEach(function (r) {
    const c = String(r[0]).trim().toUpperCase();
    if (c && r[1]) out[c] = r[1];
  });
  return out;
}

/** 寫一列執行紀錄；給 row 就覆寫那一列。回傳列號 */
function log_(scope, n, msgs, row) {
  const s = sh_(N.log);
  const fails = msgs.filter(function (m) { return !/改用|補抓|執行中|^來源：|先不用|暫停使用|執行鎖暫時出錯/.test(m); }).length;
  const text = msgs.length ? msgs.join('\n') : '全部成功';
  const r = row || s.getLastRow() + 1;
  ensureRows_(s, r);
  s.getRange(r, 1, 1, 5).setValues([[nowStr_(), scope, n, fails, text.slice(0, 45000)]]);
  SpreadsheetApp.flush();
  return r;
}

/* ---------------- 共用工具 ---------------- */

function toast_(msg) {
  try { SpreadsheetApp.getActive().toast(msg, '持股資料', 8); } catch (e) { /* 排程執行時沒有畫面 */ }
}

function sh_(name) {
  const s = SpreadsheetApp.getActive().getSheetByName(name);
  if (!s) throw new Error('找不到工作表：' + name);
  return s;
}

function ensureRows_(s, n) {
  const max = s.getMaxRows();
  if (n > max) s.insertRowsAfter(max, n - max + 200);
}

function cfg_(label, dflt) {
  const v = sh_(N.cfg).getRange('A2:B20').getValues();
  for (let i = 0; i < v.length; i++) {
    if (String(v[i][0]).indexOf(label) === 0) return v[i][1] === '' ? dflt : v[i][1];
  }
  return dflt;
}

function codes_(name) {
  const s = sh_(name);
  const last = Math.min(s.getLastRow(), MAX_STOCKS + 1);
  if (last < 2) return [];
  const seen = {};
  return s.getRange(2, 1, last - 1, 1).getDisplayValues()
    .map(function (r) { return String(r[0]).trim().toUpperCase(); })
    .filter(function (c) { if (!c || seen[c]) return false; seen[c] = true; return true; });
}

function nameOf_(info, c) { return (info[c] && info[c].name) || ''; }

/**
 * 分批平行抓取。opts.json 解析 JSON；opts.charset 指定編碼（公開資訊觀測站是 Big5）。
 * 只有 429／5xx 會再試一次；連線逾時、402、403、404 不重試，避免拖垮 6 分鐘上限。
 */
function fetchAll_(urls, headers, opts) {
  opts = opts || {};
  const out = [];
  const CH = 8;
  for (let i = 0; i < urls.length; i += CH) {
    const part = urls.slice(i, i + CH);
    let res;
    try {
      res = UrlFetchApp.fetchAll(part.map(function (u) { return { url: u, muteHttpExceptions: true, headers: headers }; }));
    } catch (e) {
      res = part.map(function () { return { error: String(e && e.message || e) }; });
    }
    res.forEach(function (r, j) {
      let o = parseResp_(r, opts);
      if (!o.ok && (o.code === 429 || o.code >= 500)) {
        Utilities.sleep(1500);
        try { o = parseResp_(UrlFetchApp.fetch(part[j], { muteHttpExceptions: true, headers: headers }), opts); }
        catch (e) { o = { ok: false, err: '連線失敗：' + String(e && e.message || e).slice(0, 100) }; }
      }
      out.push(o);
    });
    if (i + CH < urls.length) Utilities.sleep(300);
  }
  return out;
}

function parseResp_(r, opts) {
  if (!r || r.error) return { ok: false, err: '連線失敗' + (r && r.error ? '：' + r.error.slice(0, 100) : '') };
  const code = r.getResponseCode();
  const t = opts.charset ? r.getContentText(opts.charset) : r.getContentText();
  if (code !== 200) return { ok: false, code: code, err: 'HTTP ' + code + ' ' + t.slice(0, 100).replace(/\s+/g, ' ') };
  if (!opts.json) return { ok: true, code: code, text: t };
  try {
    const d = JSON.parse(t);
    if (d && d.status !== undefined && d.status !== 200 && d.msg) return { ok: false, code: d.status, err: 'FinMind：' + d.msg };
    return { ok: true, code: code, data: d };
  } catch (e) {
    return { ok: false, code: code, err: '回應不是 JSON：' + t.slice(0, 100).replace(/\s+/g, ' ') };
  }
}

/**
 * 程式設定（金鑰、已查過的月份、暫停的來源）。Google 內部儲存偶爾逾時，
 * 讀取時重試一次，仍失敗就當作沒有設定；寫入失敗只略過，不影響這次更新。
 */
let PROPS_ = null;
function prop_(k) {
  if (!PROPS_) {
    for (let i = 0; i < 2 && !PROPS_; i++) {
      try { PROPS_ = PropertiesService.getScriptProperties().getProperties(); }
      catch (e) { Utilities.sleep(1500); }
    }
    if (!PROPS_) PROPS_ = {};
  }
  return PROPS_[k] || null;
}
function setProp_(k, v) {
  prop_(k);
  try {
    const p = PropertiesService.getScriptProperties();
    if (v === null) { p.deleteProperty(k); delete PROPS_[k]; }
    else { p.setProperty(k, v); PROPS_[k] = v; }
  } catch (e) { /* 寫不進去就下次再記 */ }
}

function elapsed_() { return Date.now() - START_; }

function num_(v) {
  if (v === null || v === undefined || v === '') return '';
  const n = Number(v);
  return isFinite(n) ? n : '';
}
function toNum_(s) { return num_(String(s).replace(/,/g, '').trim() === '-' ? '' : String(s).replace(/,/g, '').trim()); }
function round_(v, d) { const p = Math.pow(10, d); return Math.round(v * p) / p; }

/* 日期：試算表日期序號（1899-12-30 為 0），避免時區造成差一天 */
function serial_(y, m, d) { return (Date.UTC(y, m - 1, d) - Date.UTC(1899, 11, 30)) / 86400000; }
function serialFromStr_(s) { const p = parse_(String(s).slice(0, 10)); return serial_(p.y, p.m, p.d); }
function parse_(s) { const a = s.split('-').map(Number); return { y: a[0], m: a[1], d: a[2] }; }
function today_() {
  const s = Utilities.formatDate(new Date(), TZ, 'yyyy-MM-dd');
  const p = parse_(s);
  return { y: p.y, m: p.m, d: p.d, str: s, serial: serial_(p.y, p.m, p.d) };
}
function shiftDays_(p, days) {
  return Utilities.formatDate(new Date(Date.UTC(p.y, p.m - 1, p.d) + days * 86400000), 'UTC', 'yyyy-MM-dd');
}
function monthSameDay_(p, k) {
  return Utilities.formatDate(new Date(Date.UTC(p.y, p.m - 1 + k, p.d)), 'UTC', 'yyyy-MM-dd');
}
function toSerial_(v) {
  if (v instanceof Date) {
    return serialFromStr_(Utilities.formatDate(v, SpreadsheetApp.getActive().getSpreadsheetTimeZone(), 'yyyy-MM-dd'));
  }
  return Number(v);
}
function dateStr_(serial) {
  return Utilities.formatDate(new Date(Date.UTC(1899, 11, 30) + serial * 86400000), 'UTC', 'yyyy-MM-dd');
}
function nowStr_() { return Utilities.formatDate(new Date(), TZ, 'yyyy-MM-dd HH:mm'); }
