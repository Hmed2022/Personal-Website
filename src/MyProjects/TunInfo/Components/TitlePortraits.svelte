<script>
  // New animated title (Title.svelte is kept). Same portrait composition, but:
  //  - hovering a face (only the face itself, not its empty corners) reveals the real
  //    engraved portrait from the banknote, lifts it to the front and names it
  //  - on touch screens, tap a face
  //  - images are local, compressed copies (were 2-3 MB each from ibb)
  import { onMount } from 'svelte';
  import { fade } from 'svelte/transition';
  import { zellige, frieze, star } from './tunisianPatterns.js';
  import { t, pick, isAr } from '../i18n.js';
  import { realNotes } from '../Data Viz/Timeline/noteImage.js';   // "Real notes": show the engraved faces

  const IMG = import.meta.glob('./portraits/*.webp', { eager: true, as: 'url' });
  const src = (k) => IMG[`./portraits/${k}.webp`];

  // DOM order = stacking order of the original composition; top/left in % of a 1000x900 canvas.
  // TIGHTEN pulls every face towards the centre so the group reads as one crowd.
  const TIGHT_X = 0.72, TIGHT_Y = 0.8, CX = 57;
  const FACES_RAW = [
    { k: 'hannibal-new', name: 'Hannibal', note: '5 dinars · 2014', nameAr: 'حنبعل', noteAr: '5 لاف (دينارات) · 2014', top: 20, left: 43, h: 250 },
    { k: 'hannibal-old', name: 'Hannibal', note: '5 dinars · 1993', nameAr: 'حنبعل', noteAr: '5 لاف (دينارات) · 1993', top: 1, left: 20, h: 300 },
    { k: 'amami', name: 'Slaheddine El Amami', note: '5 dinars · 2022', nameAr: 'صلاح الدين العمامي', noteAr: '5 لاف (دينارات) · 2022', top: 1, left: 94, h: 280 },
    { k: 'bourguiba-young', name: 'Habib Bourguiba, young', note: 'the first notes, 1958 – 1973', nameAr: 'الحبيب بورقيبة شباب', noteAr: 'الأوراق الأولى، 1958 – 1973', top: 22, left: 74, h: 280 },
    { k: 'chebbi30', name: 'Abou El Kacem Chebbi', note: '30 dinars · 1997', nameAr: 'أبو القاسم الشابي', noteAr: '30 ألف (دينار) · 1997', top: 20, left: 105, h: 300 },
    { k: 'nouira', name: 'Hedi Nouira', note: '50 dinars · 2022', nameAr: 'الهادي نويرة', noteAr: '50 ألف (دينار) · 2022', top: 30, left: 10, h: 270 },
    { k: 'tawhida', name: 'Tawhida Ben Cheikh', note: '10 dinars · 2020', nameAr: 'توحيدة بن الشيخ', noteAr: '10 لاف (دينارات) · 2020', top: 25, left: 30, h: 250 },
    { k: 'chebbi10', name: 'Abou El Kacem Chebbi', note: '10 dinars · 2013', nameAr: 'أبو القاسم الشابي', noteAr: '10 لاف (دينارات) · 2013', top: 20, left: 60, h: 240 },
    { k: 'khaldoun', name: 'Ibn Khaldoun', note: '10 dinars · 1994', nameAr: 'ابن خلدون', noteAr: '10 لاف (دينارات) · 1994', top: 40, left: 55, h: 240 },
    { k: 'bourguiba-old', name: 'Habib Bourguiba, older', note: 'notes of the 1970s and 80s', nameAr: 'الحبيب بورقيبة كبير في العمر', noteAr: 'أوراق السبعينيات والثمانينيات', top: 30, left: 87, h: 280 },
    { k: 'elissa', name: 'Elissa (Dido)', note: '10 dinars · 2005', nameAr: 'عليسة (ديدون)', noteAr: '10 لاف (دينارات) · 2005', top: 50, left: 70, h: 220, base: 0 },
    { k: 'hached', name: 'Farhat Hached', note: '20 dinars · 2017', nameAr: 'فرحات حشاد', noteAr: '20 ألف (دينار) · 2017', top: 46, left: 40, h: 250, base: 2.5 },
    { k: 'kheireddine', name: 'Kheireddine Pacha', note: '20 dinars · 2011', nameAr: 'خير الدين باشا', noteAr: '20 ألف (دينار) · 2011', top: 40, left: 15, h: 300, base: 0 },
    { k: 'rachiq', name: 'Ibn Rachiq', note: '50 dinars · 2011', nameAr: 'ابن رشيق', noteAr: '50 ألف (دينار) · 2011', top: 45, left: 90, h: 250, base: 0 },
  ];
  // The front row (faces with `base`) sits on one flat baseline; `base` is the transparent strip under the drawing, in px.
  const BASELINE = 588, CANVAS_H = 900;
  // clicking a face opens the person's Wikipedia page (English; El Amami only has a French one)
  const WIKI = {
    'hannibal-new': 'https://en.wikipedia.org/wiki/Hannibal', 'hannibal-old': 'https://en.wikipedia.org/wiki/Hannibal',
    amami: 'https://fr.wikipedia.org/wiki/Slaheddine_El_Amami',
    'bourguiba-young': 'https://en.wikipedia.org/wiki/Habib_Bourguiba', 'bourguiba-old': 'https://en.wikipedia.org/wiki/Habib_Bourguiba',
    chebbi30: 'https://en.wikipedia.org/wiki/Aboul-Qacem_Echebbi', chebbi10: 'https://en.wikipedia.org/wiki/Aboul-Qacem_Echebbi',
    nouira: 'https://en.wikipedia.org/wiki/H%C3%A9di_Amara_Nouira', tawhida: 'https://en.wikipedia.org/wiki/Tewhida_Ben_Sheikh',
    khaldoun: 'https://en.wikipedia.org/wiki/Ibn_Khaldun', elissa: 'https://en.wikipedia.org/wiki/Dido', hached: 'https://en.wikipedia.org/wiki/Farhat_Hached',
    kheireddine: 'https://en.wikipedia.org/wiki/Hayreddin_Pasha', rachiq: 'https://en.wikipedia.org/wiki/Ibn_Rachiq',
  };
  // Tunisian version: the Arabic Wikipedia page (titles taken from Wikipedia's own language links)
  const AR = (t) => 'https://ar.wikipedia.org/wiki/' + encodeURIComponent(t.replace(/ /g, '_'));
  const WIKI_AR = {
    'hannibal-new': AR('حنبعل'), 'hannibal-old': AR('حنبعل'), amami: AR('صلاح الدين العمامي'),
    'bourguiba-young': AR('الحبيب بورقيبة'), 'bourguiba-old': AR('الحبيب بورقيبة'),
    chebbi30: AR('أبو القاسم الشابي'), chebbi10: AR('أبو القاسم الشابي'),
    nouira: AR('الهادي نويرة'), tawhida: AR('توحيدة بن الشيخ'),
    khaldoun: AR('ابن خلدون'), elissa: AR('عليسة'), hached: AR('فرحات حشاد'),
    kheireddine: AR('خير الدين التونسي'), rachiq: AR('ابن رشيق القيرواني'),
  };
  const openWiki = (i) => { if (i == null) return; const k = FACES[i].k; const u = ($isAr && WIKI_AR[k]) || WIKI[k]; if (u) window.open(u, '_blank', 'noopener'); };
  const FACES = FACES_RAW.map((f) => ({
    ...f,
    left: CX + (f.left - CX) * TIGHT_X,
    top: f.base != null ? ((BASELINE - f.h + f.base) / CANVAS_H) * 100 : f.top * TIGHT_Y,
  }));

  // composition bounds on the canvas, used to scale it to the screen width
  const COMP_W = 960, COMP_H = 600, COMP_CX = 699;
  let stageW = COMP_W;
  // On laptops the whole title (heading + portraits + caption) should fit the screen height too.
  let vh = 900, headH = 200, capH = 40, topOffset = 0;
  const CHROME = 110;   // borders, gaps and padding around the portraits
  $: fitH = Math.max(260, vh - topOffset - headH - capH - CHROME);
  // as big as possible (up to 1.4× the drawn size) while the whole title, bands and caption included, fits on one screen
  const MAX_S = 1.4;
  $: s = stageW > 640 ? Math.min(MAX_S, stageW / COMP_W, fitH / COMP_H) : Math.min(1, stageW / COMP_W);

  let hovered = null;   // index under the pointer / focused (faces only reveal on hover, tap or focus)
  $: shown = hovered;

  // ---- pixel-accurate hit testing: is the pointer over an opaque part of a face? ----
  const masks = [];     // { w, h, a: Uint8ClampedArray } per face (small alpha maps)
  const els = [];
  function alphaAt(i, x, y) {
    const m = masks[i], el = els[i];
    if (!m || !el) return 0;
    const r = el.getBoundingClientRect();
    if (x < r.left || x > r.right || y < r.top || y > r.bottom) return 0;
    const u = Math.min(m.w - 1, Math.floor(((x - r.left) / r.width) * m.w));
    const v = Math.min(m.h - 1, Math.floor(((y - r.top) / r.height) * m.h));
    return m.a[(v * m.w + u) * 4 + 3];
  }
  function faceAt(x, y) {
    if (hovered != null && alphaAt(hovered, x, y) > 40) return hovered;   // the lifted face is on top
    for (let i = FACES.length - 1; i >= 0; i--) if (alphaAt(i, x, y) > 40) return i;
    return null;
  }

  function onMove(e) {
    if (e.pointerType !== 'mouse') return;
    hovered = faceAt(e.clientX, e.clientY);
  }
  // touch: first tap shows the engraved face and its name, a second tap on it opens its Wikipedia page
  function onTap(e) {
    if (e.pointerType === 'mouse') return;
    const i = faceAt(e.clientX, e.clientY);
    if (i != null && i === hovered) openWiki(i);
    else hovered = i;
  }
  // mouse: click the face under the pointer; keyboard (Enter / Space on a focused face): the focused one
  function onClick(e) {
    if (e.detail === 0) return openWiki(hovered);
    if (e.pointerType && e.pointerType !== 'mouse') return;
    openWiki(faceAt(e.clientX, e.clientY));
  }

  let tpEl;
  // space above the title (site menu, page margin), at most 140px. Measured again once the page has settled:
  // on the first frame the site menu or the loading screen can still be above it, which made the portraits too small.
  const measureTop = () => { if (tpEl) topOffset = Math.min(140, Math.max(0, tpEl.getBoundingClientRect().top + window.scrollY)); };
  onMount(() => {
    measureTop();
    requestAnimationFrame(() => requestAnimationFrame(measureTop));
    const late = [setTimeout(measureTop, 300), setTimeout(measureTop, 1200)];
    document.fonts?.ready.then(measureTop);
    window.addEventListener('load', measureTop);
    window.addEventListener('resize', measureTop);
    // alpha maps from the drawn portraits (same size as the real ones)
    FACES.forEach((f, i) => {
      const img = new Image();
      img.onload = () => {
        const w = 90, h = Math.max(1, Math.round((img.naturalHeight / img.naturalWidth) * w));
        const c = document.createElement('canvas');
        c.width = w; c.height = h;
        const ctx = c.getContext('2d', { willReadFrequently: true });
        ctx.drawImage(img, 0, 0, w, h);
        masks[i] = { w, h, a: ctx.getImageData(0, 0, w, h).data };
      };
      img.src = src(f.k + '-d');
      new Image().src = src(f.k + '-r');          // preload the real faces so the reveal is instant
    });

    return () => { late.forEach(clearTimeout); window.removeEventListener('load', measureTop); window.removeEventListener('resize', measureTop); };
  });
</script>

<svelte:window bind:innerHeight={vh} />

<header class="tp" class:real={$realNotes} bind:this={tpEl} style="--zellige:{zellige}; --frieze:{frieze}; --star:{star};">
  <div class="band top" aria-hidden="true"></div>

  <div class="heading" bind:clientHeight={headH}>
    <span class="rosette" aria-hidden="true"></span>
    <p class="kicker">{$t('tpKicker')}</p>
    <h1 lang="en" dir="ltr">What Can Tunisia's Banknotes <span>Tell You?</span></h1>
    <p class="sub">{$pick("Know Tunisia's history through its banknotes", 'اعرف تاريخ تونس من خلال أوراقها النقدية')}</p>
    <p class="byline">{$t('byline')}</p>
  </div>

  <div class="stage" bind:clientWidth={stageW} style="height:{COMP_H * s}px" style:cursor={hovered != null ? "pointer" : "default"}
       on:pointermove={onMove} on:pointerleave={() => (hovered = null)} on:pointerdown={onTap} on:click={onClick}>
    <div class="canvas" style="transform: scale({s}) translateX(-{COMP_CX}px)">
      {#each FACES as f, i}
        <button type="button" class="face" bind:this={els[i]}
                class:on={shown === i} class:dim={shown != null && shown !== i}
                style="top:{f.top}%; left:{f.left}%; z-index:{shown === i ? 60 : i + 1}"
                aria-label={`${$pick(f.name, f.nameAr)}, ${$pick(f.note, f.noteAr)}. Opens Wikipedia`} tabindex="0"
                on:focus={() => (hovered = i)} on:blur={() => (hovered = null)}>
          <img class="d" src={src(f.k + '-d')} alt="" style="height:{f.h}px" draggable="false" />
          <img class="r" src={src(f.k + '-r')} alt="" style="height:{f.h}px" draggable="false" />
        </button>
      {/each}
    </div>
  </div>

  <div class="caption" aria-live="polite" bind:clientHeight={capH}>
    {#key shown}
      {#if shown != null}
        <p in:fade={{ duration: 200 }}><b>{$pick(FACES[shown].name, FACES[shown].nameAr)}</b><span>{$pick(FACES[shown].note, FACES[shown].noteAr)}</span></p>
      {:else}
        <p class="hint" in:fade={{ duration: 200 }}><span class="h-mouse">{$t('tpHint')}</span><span class="h-touch">{$t('tpHintTouch')}</span></p>
      {/if}
    {/key}
  </div>

  <div class="band bottom" aria-hidden="true"></div>
</header>

<style>
  @import url('https://fonts.googleapis.com/css2?family=Acme&display=swap');
  @font-face {
    font-family: 'HacenSaudi';
    src: url('../Assets/Fonts/Hacen Saudi Arabia.ttf') format('truetype');
    font-display: swap;
  }

  .tp {
    position: relative;
    width: 100%;
    max-width: 1240px;   /* wider on big screens, see below: the blue bands run longer */
    margin: 0 auto;
    padding: 0;           /* the bottom band is the title's last edge: no tiles below it */
    overflow: hidden;
    text-align: center;
    font-family: Quicksand, Tajawal, sans-serif;
    color: #3D2A22;
    background: var(--tn-paper, #FAF3E8);   /* covers the page pattern so the title's own zellige is the only one */
  }
  /* faint zellige wall behind everything, fading out towards the centre */
  .tp::before {
    content: ''; position: absolute; inset: 0; z-index: 0; pointer-events: none;
    background-image: var(--zellige); background-size: 128px 128px; opacity: .13;
    -webkit-mask: radial-gradient(ellipse 70% 65% at 50% 55%, transparent 35%, #000 85%);
            mask: radial-gradient(ellipse 70% 65% at 50% 55%, transparent 35%, #000 85%);
  }
  .band { position: relative; z-index: 1; height: 18px; background-image: var(--frieze); background-size: 36px 18px; background-repeat: repeat-x; }
  .band.top { margin-bottom: 1rem; }
  .band.bottom { margin-top: .6rem; }

  /* fixed line height (the Arabic page sets 1.75): the heading must be as tall in both languages, or the portraits, sized to fit what is left of the screen, change size */
  .heading, .caption { line-height: 1.5; }
  .heading { position: relative; z-index: 2; padding: 0 1rem; }
  .rosette {
    display: block; width: 34px; height: 34px; margin: 0 auto .4rem;
    background-image: var(--star); background-size: contain; background-repeat: no-repeat;
    animation: spin 40s linear infinite;
  }
  @keyframes spin { to { transform: rotate(360deg); } }
  .kicker { margin: 0; font-size: .78rem; font-weight: 700; letter-spacing: .28em; text-transform: uppercase; color: #B5523B; }
  h1 {
    margin: .25rem 0 0; font-family: 'Acme', Quicksand, sans-serif; font-weight: 400;
    font-size: clamp(1.9rem, 4.6vw, 3.6rem); line-height: 1.08; letter-spacing: .01em; color: #1E3F5C;
  }
  h1 span { color: #1E5B8C; }   /* Acme has one weight and no italic: the colour sets it apart */
  .byline { margin: .35rem 0 0; font-size: .85rem; font-weight: 600; color: rgba(61, 90, 115, .75); }
  .sub { margin: .35rem 0 0; font-size: clamp(.92rem, 1.6vw, 1.08rem); font-weight: 700; color: #3D5A73; letter-spacing: .02em; }

  /* ---- portraits ---- */
  .stage { position: relative; z-index: 1; width: 100%; max-width: 1344px; margin: .6rem auto 0; touch-action: manipulation; }
  .canvas { position: absolute; top: 0; left: 50%; width: 1000px; height: 900px; transform-origin: 0 0; }
  .face {
    position: absolute; display: block; padding: 0; border: 0; background: none; cursor: pointer;
    pointer-events: none;              /* hits are decided by the opaque pixels, see faceAt() */
    transition: transform .45s cubic-bezier(.2, .8, .2, 1), filter .45s, opacity .45s;
    transform-origin: 50% 100%;
  }
  .face:focus-visible { outline: 3px solid #1E5B8C; outline-offset: 4px; border-radius: 8px; }
  .face img { display: block; width: auto; user-select: none; -webkit-user-drag: none; transition: opacity .5s; }
  .face .r { position: absolute; inset: 0; opacity: 0; }
  .face.on { transform: translateY(-10px) scale(1.06); filter: drop-shadow(0 10px 14px rgba(30, 63, 92, .35)); }
  .face.on .r { opacity: 1; }
  .face.on .d { opacity: 0; }
  .tp.real .face .r { opacity: 1; }
  .tp.real .face .d { opacity: 0; }
  .face.dim { filter: saturate(.55) brightness(1.04); }   /* others stay fully opaque */

  .caption { position: relative; z-index: 2; min-height: 2.4rem; display: grid; place-items: center; padding: 0 1rem; }
  .caption p { grid-area: 1 / 1; margin: 0; display: flex; flex-wrap: wrap; justify-content: center; align-items: baseline; gap: .2rem .6rem; }
  .caption b { font-family: 'Acme', Quicksand, sans-serif; font-weight: 400; font-size: 1.35rem; color: #1E3F5C; }
  .caption span { font-size: .9rem; font-weight: 700; color: #B5523B; }
  .h-touch { display: none; }
  .caption .hint { font-size: .85rem; font-weight: 600; color: rgba(61, 42, 34, .65); }

  @media (hover: none) {
    .h-mouse { display: none; }
    .h-touch { display: inline !important; }
  }
  @media (min-width: 1400px) { .tp { max-width: min(1640px, 100%); } }
  @media (max-width: 640px) {
    .band.top { margin-bottom: 1rem; }
    .kicker { letter-spacing: .2em; font-size: .7rem; }
    .caption b { font-size: 1.05rem; }
  }
  @media (prefers-reduced-motion: reduce) {
    .rosette { animation: none; }
    .face, .face img { transition-duration: .01ms; }
  }
</style>
