// Language for the Tunisian banknotes piece: 'en' or 'ar' (Tunisian Arabic, Derja). Remembered between visits.
//   import { lang, t, isAr } from '../i18n.js'   ->  {$t('key')}   {$t('key', { n: 3 })}   {#if $isAr}
// Strings live in strings.js as { key: { en, ar } }; {name} placeholders are filled from vars.
import { writable, derived } from 'svelte/store';
import STRINGS from './strings.js';

const KEY = 'tuninfo-lang';
// The Arabic side is Tunisian Derja, not MSA (set to false to hide the switch and go back to English only)
export const AR_ENABLED = true;
function initial() {
	if (!AR_ENABLED) return 'en';
	try {
		const saved = localStorage.getItem(KEY);
		if (saved === 'en' || saved === 'ar') return saved;
	} catch (e) { /* storage blocked */ }
	return 'en';
}

export const lang = writable(typeof window === 'undefined' ? 'en' : initial());
lang.subscribe((l) => { try { localStorage.setItem(KEY, l); } catch (e) { /* ignore */ } });

export const isAr = derived(lang, (l) => l === 'ar');
export const dir = derived(lang, (l) => (l === 'ar' ? 'rtl' : 'ltr'));
// value for lang="" attributes: Arabic as spoken in Tunisia
export const htmlLang = derived(lang, (l) => (l === 'ar' ? 'ar-TN' : 'en'));

function fill(s, vars) {
	return vars ? s.replace(/\{(\w+)\}/g, (m, k) => (vars[k] ?? m)) : s;
}
export const t = derived(lang, (l) => (key, vars) => {
	const e = STRINGS[key];
	if (!e) return key;
	return fill(e[l] ?? e.en, vars);
});
// pick between two values: $pick(english, arabic)
export const pick = derived(lang, (l) => (en, ar) => (l === 'ar' && ar != null && ar !== '' ? ar : en));

// "5 dinars" / "5 لاف (دينارات)", "20 ألف (دينار)", the way it's said in Tunisia
export function dinarsText(v, l) {
	const n = +v;
	if (l === 'ar') {
		if (n === 0.5) return 'نص دينار';
		if (n === 1) return 'دينار';
		if (n === 2) return 'زوز دينارات';
		if (n >= 3 && n <= 10) return `${n} لاف (دينارات)`;
		return `${n} ألف (دينار)`;
	}
	if (n === 0.5) return '½ dinar';
	return `${n} ${n === 1 ? 'dinar' : 'dinars'}`;
}
export const money = derived(lang, (l) => (v) => dinarsText(v, l));
// "2 years" / "عامين", the way it's said in Tunisia
export function yearsText(v, l) {
	const n = +v;
	if (l === 'ar') {
		if (n === 1) return 'عام';
		if (n === 2) return 'عامين';
		if (Number.isInteger(n) && n >= 3 && n <= 10) return `${n} سنين`;
		return `${n} عام`;
	}
	return `${n} ${n === 1 ? 'year' : 'years'}`;
}
export const yrs = derived(lang, (l) => (v) => yearsText(v, l));
// short value label: "½ DT" / "½ د.ت"
export const dtLabel = derived(lang, (l) => (v) => `${+v === 0.5 ? '½' : v} ${l === 'ar' ? 'د.ت' : 'DT'}`);
