<script>
  // The two places on Ben Ali's notes that carried his name, and what they are called now.
  // Both were renamed after the 2011 revolution, and neither came back on a note.
  // The notes lie on the page (no card), and follow the piece's Illustrations / Real notes switch.
  // Pressing a note swaps it for the note that replaced it, then the new name appears, and last the
  // red pen crosses out the old one. Pressing again goes back to before 2011.
  import { t, money, isAr } from '../i18n.js';
  import { realNotes, realPhoto, noteImage } from '../Data Viz/Timeline/noteImage.js';
  import notes from '../Data Viz/Timeline/Data/data.js';

  // flat illustrations of the notes (the same drawings as the rest of the piece)
  const NOTE = import.meta.glob('../Data Viz/Timeline/Banknotes/Banknote-*.png', { eager: true, as: 'url' });
  const illus = (nn) => NOTE[`../Data Viz/Timeline/Banknotes/Banknote-${nn}.png`];
  // drawings of sides the piece had no illustration for (the backs of the two 50 dinars notes)
  const EXTRA = import.meta.glob('./renamed/*.{svg,webp,png,jpg}', { eager: true, as: 'url' });
  const extra = (name) => Object.entries(EXTRA).find(([p]) => p.split('/').pop().replace(/\.[^.]+$/, '') === name)?.[1];
  const find = (v, y) => notes.find((n) => +n.Value === v && +n.Issued === y) || { Value: v, Issued: y };
  const photo = (v, y, side) => realPhoto(find(v, y), side);

  // Wikipedia: there is no English article on the mosque, so English links to the French one
  const W = (lang, title) => `https://${lang}.wikipedia.org/wiki/${encodeURIComponent(title.replace(/ /g, '_'))}`;
  const PLACES = [
    // the airport is on the back of the 50 dinars (2008, dated 2009 on the card); the 2011 note shows Place du Gouvernement instead
    { tilt: -2.2, place: 'rnWhereAirport', old: 'rnOldAirport', now: 'rnNewAirport',
      wiki: { en: W('en', 'Enfidha–Hammamet International Airport'), ar: W('ar', 'مطار النفيضة الحمامات الدولي') },
      before: { value: 50, year: 2009, illus: extra('illus-50-2008-back'), photo: photo(50, 2008, 'back') },
      after: { value: 50, year: 2011, illus: extra('illus-50-2011-back'), photo: photo(50, 2011, 'back') } },
    // the mosque is on the front of the 10 dinars of 2005, beside Elissa; the next 10 dinars (2013) has Chebbi
    { tilt: 1.8, place: 'rnWhereMosque', old: 'rnOldMosque', now: 'rnNewMosque',
      wiki: { en: W('fr', 'Mosquée Mâlik ibn Anas'), ar: W('ar', 'جامع مالك بن أنس') },
      before: { value: 10, year: 2005, illus: illus('09'), photo: photo(10, 2005, 'front') },
      after: { value: 10, year: 2013, illus: noteImage(find(10, 2013)), photo: photo(10, 2013, 'front') } },
  ];

  $: real = $realNotes;
  const src = (n, real) => (real || !n.illus ? n.photo : n.illus);

  // after = the 2011 state (new note, new name, old name crossed out)
  let after = PLACES.map(() => false);
  const toggle = (i) => { after[i] = !after[i]; after = after; };
</script>

<figure class="rn" class:ar={$isAr}>
  <figcaption>
    <p class="k">{$t('rnKicker')}</p>
    <h3>{$t('rnTitle')}</h3>
    <p class="sub">{$t('rnSub')}</p>
  </figcaption>
  <div class="grid">
    {#each PLACES as p, i}
      {@const n = after[i] ? p.after : p.before}
      <div class="item" class:after={after[i]}>
        <button type="button" class="note" style="--tilt:{p.tilt}deg" on:click={() => toggle(i)} aria-pressed={after[i]}
                aria-label={after[i] ? `${$money(p.after.value)} ${p.after.year}` : `${$money(p.before.value)} ${p.before.year}`}>
          <img class="b" src={src(p.before, real)} alt="" draggable="false" />
          <img class="a" src={src(p.after, real)} alt="" draggable="false" />
          <span class="chip">{$money(n.value)} · {n.year}</span>
        </button>
        <span class="place">{$t(p.place)}</span>
        <a class="old" href={$isAr ? p.wiki.ar : p.wiki.en} target="_blank" rel="noopener"><span class="pen">{$t(p.old)}</span></a>
        <span class="arrow" aria-hidden="true">
          <svg viewBox="0 0 24 34"><path d="M12 2 C 10 12, 14 20, 12 30" /><path d="M5 23 L 12 31 L 19 23" /></svg>
          <span>{$t('rnSince')}</span>
        </span>
        <a class="now" href={$isAr ? p.wiki.ar : p.wiki.en} target="_blank" rel="noopener" tabindex={after[i] ? 0 : -1}>{$t(p.now)}</a>
      </div>
    {/each}
  </div>
  <p class="hint">{$t('rnHint')}</p>
</figure>

<style>
  .rn { max-width: 52rem; margin: 0 auto 2.6rem; padding: 0; box-sizing: border-box; font-family: Quicksand, Tajawal, sans-serif; color: #3D2A22; }
  figcaption { text-align: center; margin-bottom: 1.6rem; }
  .k { margin: 0; font: 700 .7rem Quicksand, Tajawal, sans-serif; letter-spacing: .14em; text-transform: uppercase; color: #6E3F8C; }
  h3 { margin: .2rem 0 .3rem; font: 700 1.45rem/1.3 Quicksand, Tajawal, sans-serif; color: #1E3F5C; }
  .sub { margin: 0 auto; max-width: 34rem; font-size: .95rem; line-height: 1.55; color: #6B5A50; }
  .ar .k { letter-spacing: 0; font-size: .8rem; }

  .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 2.4rem; align-items: start; }
  /* no card: the note lies on the page, the names are written under it */
  .item { display: flex; flex-direction: column; align-items: center; text-align: center; }
  .note { all: unset; box-sizing: border-box; position: relative; display: block; width: 100%; transform: rotate(var(--tilt)); cursor: pointer; -webkit-tap-highlight-color: transparent; }
  .note:focus-visible { outline: 3px solid #1E5B8C; outline-offset: 6px; border-radius: 6px; }
  .note img { display: block; width: 100%; height: auto; border-radius: 4px; box-shadow: 0 10px 22px rgba(61, 42, 34, .22), 0 2px 4px rgba(61, 42, 34, .12); transition: opacity .5s ease; }
  /* the note that replaced it sits on top, hidden until pressed (same frame: both notes are drawn at the same proportions) */
  .note img.a { position: absolute; inset: 0; height: 100%; object-fit: cover; opacity: 0; }
  .after .note img.a { opacity: 1; }
  .after .note img.b { opacity: 0; }
  .chip { position: absolute; top: -.7rem; inset-inline-end: .8rem; padding: .2rem .7rem; border-radius: 999px; background: #FFFBF4; border: 1px solid #E6DCCF; box-shadow: 0 2px 6px rgba(61, 42, 34, .12); font: 800 .8rem Quicksand, Tajawal, sans-serif; color: #8C3B2A; white-space: nowrap; }

  .place { margin: 1.4rem 0 .45rem; font-size: .78rem; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; color: #8C6A5C; }
  .ar .place { letter-spacing: 0; font-size: .88rem; }

  /* the old name, crossed out by a red pen that draws itself (each wrapped line gets its own stroke) */
  a.old, a.now { text-decoration: none; }
  a.old:hover .pen, a.now:hover { text-decoration: underline; text-decoration-thickness: 1px; text-underline-offset: 4px; }
  .old { font-weight: 800; font-size: 1.12rem; line-height: 1.55; color: #3D2A22; transition: color .3s ease; }
  .pen {
    padding: 0 .2rem; -webkit-box-decoration-break: clone; box-decoration-break: clone;
    background: linear-gradient(#C62F2F, #C62F2F) no-repeat; background-size: 0% 4px; background-position: 0 58%;
    transition: background-size .25s ease;
  }
  .ar .pen { background-position: 100% 48%; }   /* the pen starts from the right in Arabic */
  .after .old { color: #9A8A80; transition: color .5s ease 1.3s; }
  .after .pen { background-size: 100% 4px; transition: background-size .6s cubic-bezier(.6, .1, .3, 1) 1.2s; }   /* the pen comes last */

  .arrow { margin: .4rem 0; display: flex; align-items: center; gap: .35rem; color: #B5523B; opacity: 0; transform: translateY(-4px); transition: opacity .2s ease, transform .2s ease; }
  .arrow svg { width: 1rem; height: 1.5rem; fill: none; stroke: currentColor; stroke-width: 2.2; stroke-linecap: round; stroke-linejoin: round; }
  .arrow span { font: 600 1.15rem/1 Caveat, 'Segoe Print', cursive; }
  .ar .arrow span { --tn-ar-font: 'FF Yaseer'; font: 400 1.05rem/1.2 'FF Yaseer', Tajawal, sans-serif; }
  .now { display: inline-block; font-weight: 800; font-size: 1.2rem; line-height: 1.35; color: #1E5B8C; opacity: 0; pointer-events: none; transform: translateY(-6px); transition: opacity .2s ease, transform .2s ease; }
  .after .arrow { opacity: 1; transform: none; transition: opacity .4s ease .35s, transform .4s ease .35s; }
  .after .now { opacity: 1; pointer-events: auto; transform: none; transition: opacity .45s ease .6s, transform .45s ease .6s; }

  .hint { margin: 1.6rem 0 0; text-align: center; font: 600 1.05rem/1.3 Caveat, 'Segoe Print', cursive; color: #8C6A5C; }
  .ar .hint { --tn-ar-font: 'FF Yaseer'; font: 400 1rem/1.4 'FF Yaseer', Tajawal, sans-serif; }

  @media (prefers-reduced-motion: reduce) { .pen, .old, .arrow, .now, .note img, .after .pen, .after .old, .after .arrow, .after .now { transition: none; } }
  @media (max-width: 640px) {
    .grid { grid-template-columns: 1fr; gap: 2.6rem; }
    h3 { font-size: 1.2rem; }
    .note { width: 92%; }
  }
</style>
