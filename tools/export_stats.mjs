/* 問題ごとの正答率（qstats）と作者の難易度固定（diffPins）を data/stats.json に書き出す。
   GitHub Actions が1日1回実行する（.github/workflows/stats.yml）。アプリはこのファイルを読むので、
   利用者が何人いても Firestore の読み取りはこの書き出しの分（1日 数千〜1万件程度）だけで済む。
   必要なもの: 環境変数 FIREBASE_SERVICE_ACCOUNT（リマインド通知と同じ。docs/PUSH_SETUP.md） */
import { initializeApp, cert } from 'firebase-admin/app';
import { getFirestore } from 'firebase-admin/firestore';
import { readFileSync, writeFileSync } from 'node:fs';

const MIN_N = 30;   /* sync-src/qstats.js の MIN_N と同じ。これ未満の問題は載せない */
const OUT = new URL('../data/stats.json', import.meta.url);
const raw = process.env.FIREBASE_SERVICE_ACCOUNT;
if (!raw) { console.log('FIREBASE_SERVICE_ACCOUNT が未設定のため、何もしません'); process.exit(0); }

initializeApp({ credential: cert(JSON.parse(raw)) });
const db = getFirestore();

const data = {};
const snap = await db.collection('qstats').where('n', '>=', MIN_N).get();
for (const d of snap.docs) {
  const x = d.data();
  if (!['naika', 'shouni', 'kyukyu'].includes(x.subj) || typeof x.qid !== 'number') continue;
  (data[x.subj] ||= {})[x.qid] = [x.n, x.c];
}
const pins = {};
for (const d of (await db.collection('diffPins').get()).docs) pins[d.id] = (d.data() && d.data().p) || {};

/* 中身が変わらなければ書き換えない（無駄なコミットを作らない） */
const body = { min: MIN_N, data, pins };
let prev = null;
try { prev = JSON.parse(readFileSync(OUT, 'utf8')); } catch (e) { /* 初回 */ }
if (prev && JSON.stringify({ min: prev.min, data: prev.data, pins: prev.pins }) === JSON.stringify(body)) {
  console.log('変化なし（' + snap.size + '問）');
} else {
  writeFileSync(OUT, JSON.stringify({ ts: Date.now(), ...body }) + '\n');
  console.log('書き出し: ' + snap.size + '問, 固定 ' + Object.values(pins).reduce((a, p) => a + Object.keys(p).length, 0) + '件');
}
