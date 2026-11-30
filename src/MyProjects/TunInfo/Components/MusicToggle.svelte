<script>
  // Background music for the piece: songs by Azaiez Yacine, from SoundCloud, played one after another (then from the top).
  // Browsers only allow sound after the reader does something, so it starts on the first click / key press
  // anywhere on the page (unless they muted it on an earlier visit). The round button mutes / unmutes it; the choice is remembered.
  // When a song starts, its title shows beside the button until the reader scrolls (or a few seconds pass).
  import { onMount, onDestroy } from 'svelte';
  import { fade, fly } from 'svelte/transition';
  import { t, isAr } from '../i18n.js';

  const ARTIST = 'Azaiez Yacine';
  // SoundCloud track ids (from soundcloud.com/oembed)
  const TRACKS = [
    { id: 2256733613, title: 'Massyles' },
    { id: 82046807, title: 'Bab Lemdina' },
    { id: 1513300570, title: 'Echoes' },
    { id: 124966522, title: 'Forgiveness' },
    { id: 188845897, title: 'Another Train' },
  ];
  const url = (i) => `https://api.soundcloud.com/tracks/${TRACKS[i].id}`;
  const OPTS = 'auto_play=false&show_artwork=false&visual=false&buying=false&sharing=false&download=false';
  const SRC = `https://w.soundcloud.com/player/?url=${encodeURIComponent(url(0))}&${OPTS}`;
  const KEY = 'tuninfo-music';
  const VOLUME = 35;      // 0–100: quiet, it's background music
  const SHOW_MS = 7000;   // the title shows at most this long

  let frame, widget, ready = false, playing = false, at = 0;
  let muted = false;
  try { muted = localStorage.getItem(KEY) === 'off'; } catch (e) { /* storage blocked */ }
  const save = () => { try { localStorage.setItem(KEY, muted ? 'off' : 'on'); } catch (e) { /* ignore */ } };

  function loadApi() {
    if (window.SC?.Widget) return Promise.resolve();
    return new Promise((res, rej) => {
      const s = document.createElement('script');
      s.src = 'https://w.soundcloud.com/player/api.js';
      s.onload = res; s.onerror = rej;
      document.head.appendChild(s);
    });
  }

  function play() { if (widget && ready) { widget.setVolume(VOLUME); widget.play(); } }
  function pause() { if (widget && ready) widget.pause(); }
  // next song (wraps around to the first)
  function next() {
    at = (at + 1) % TRACKS.length;
    ready = false;
    widget.load(url(at), { auto_play: !muted, show_artwork: false, visual: false, callback: () => { ready = true; widget.setVolume(VOLUME); } });
  }

  // ---- the song title beside the button ----
  let showTitle = false, shownFor = -1, hideTimer, shownAt = 0;
  function announce() {
    if (shownFor === at) return;          // only once per song (not on every resume)
    shownFor = at; showTitle = true; shownAt = Date.now();
    clearTimeout(hideTimer); hideTimer = setTimeout(() => (showTitle = false), SHOW_MS);
  }
  // scrolling hides it (ignoring the first moment, so a scroll already under way doesn't hide it instantly)
  function onScroll() { if (showTitle && Date.now() - shownAt > 800) showTitle = false; }

  // ---- the handwritten "music / mute it here" note with an arrow, until the reader scrolls on or uses the button ----
  let hint = true;
  function hintScroll() { if (hint && window.scrollY > 160) hint = false; }

  // The music tries to start as soon as the page opens. Most browsers block sound until the reader does something,
  // so if it didn't start, the first click / tap / key press anywhere on the page starts it.
  let started = false;     // the reader has interacted
  let everPlayed = false;  // a song has actually played
  function firstGesture(e) {
    if (e?.target?.closest?.('.music')) return;   // the speaker button handles its own press (see toggle)
    started = true;
    if (everPlayed) { removeGesture(); return; }
    if (!muted) play();
  }
  const EVENTS = ['pointerdown', 'keydown'];
  const removeGesture = () => EVENTS.forEach((e) => window.removeEventListener(e, firstGesture, true));

  function toggle() {
    started = true;
    // nothing has played yet (the browser blocked it): the first press starts the music instead of muting it
    if (!muted && !everPlayed) { hint = false; play(); return; }
    removeGesture();
    muted = !muted; save();
    hint = false;
    if (muted) { pause(); showTitle = false; }
    else { shownFor = -1; play(); }        // unmuting shows the title again
  }

  onMount(async () => {
    EVENTS.forEach((e) => window.addEventListener(e, firstGesture, true));
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('scroll', hintScroll, { passive: true });
    hintScroll();
    try { await loadApi(); } catch (e) { return; }   // SoundCloud unreachable: the button just stays idle
    widget = window.SC.Widget(frame);
    const E = window.SC.Widget.Events;
    widget.bind(E.READY, () => {
      ready = true;
      widget.setVolume(VOLUME);
      if (!muted) play();   // try right away (works where the browser allows it, or if the reader already clicked)
    });
    widget.bind(E.PLAY, () => { playing = true; if (!everPlayed) { everPlayed = true; removeGesture(); } if (!muted) announce(); });
    widget.bind(E.PAUSE, () => (playing = false));
    widget.bind(E.FINISH, () => { playing = false; next(); });
  });
  onDestroy(() => {
    clearTimeout(hideTimer);
    if (typeof window !== 'undefined') { removeGesture(); window.removeEventListener('scroll', onScroll); window.removeEventListener('scroll', hintScroll); }
    try { widget?.pause(); } catch (e) { /* gone */ }
  });

  $: on = playing && !muted;
  $: label = muted ? $t('musicPlay') : $t('musicMute');
</script>

<!-- the player itself stays out of sight -->
<iframe bind:this={frame} class="sc" src={SRC} title={`${ARTIST} · SoundCloud`} allow="autoplay" tabindex="-1" aria-hidden="true"></iframe>

<div class="music-wrap">
  {#if hint}
    <div class="hint" class:ar={$isAr} lang={$isAr ? 'ar-TN' : 'en'} dir="ltr" aria-hidden="true" out:fade={{ duration: 400 }}>
      <span dir={$isAr ? 'rtl' : 'ltr'}>{muted ? $t('musicHintOff') : $t('musicHint')}</span>
      <svg class="arrow" viewBox="0 0 40 46"><path d="M30 3 C 12 8, 5 22, 11 40" /><path d="M5 33 L 11 41 L 18 35" /></svg>
    </div>
  {/if}
  <button type="button" class="music" class:on aria-pressed={!muted} on:click={toggle}
          aria-label={label} title={`${label} · ${TRACKS[at].title}, ${ARTIST}`}>
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <path class="spk" d="M4 9.5h3.2L12 5.5v13l-4.8-4H4z" />
      {#if muted}
        <path d="M16 9.5l5 5M21 9.5l-5 5" />
      {:else}
        <path class="w1" d="M15.5 9a4 4 0 0 1 0 6" />
        <path class="w2" d="M18 6.5a7.5 7.5 0 0 1 0 11" />
      {/if}
    </svg>
  </button>
  {#if showTitle}
    <!-- now playing (always in English: they're the songs' own titles) -->
    <p class="now" lang="en" dir="ltr" role="status" in:fly={{ x: -8, duration: 300 }} out:fade={{ duration: 400 }}>
      <span class="note" aria-hidden="true">♪</span><b>{TRACKS[at].title}</b><span class="by">{ARTIST}</span>
    </p>
  {/if}
</div>

<style>
  .sc { position: fixed; width: 1px; height: 1px; left: -10px; bottom: 0; border: 0; opacity: 0; pointer-events: none; }
  .music-wrap { position: fixed; left: 1rem; bottom: 5.6rem;   /* above the title's bottom band, which sits near the foot of the screen */ z-index: 900; display: flex; align-items: center; gap: .5rem; }
  /* handwritten note above the button, its arrow curling down onto it */
  .hint { position: absolute; left: .3rem; bottom: calc(100% + .1rem); width: max-content; max-width: 15rem; pointer-events: none;
    display: flex; flex-direction: column; align-items: flex-start; color: #B5523B; transform: rotate(-3deg); transform-origin: 0 100%; }
  .hint span { font: 600 1.25rem/1.15 Caveat, 'Segoe Print', cursive; padding-inline-start: 1.6rem; }
  .hint.ar span { font: 400 1.05rem/1.5 'FF Yaseer', 'Tajawal', sans-serif; padding-inline-start: 1.6rem; }
  .hint .arrow { width: 2.1rem; height: auto; margin: -.1rem 0 0 .1rem; fill: none; stroke: currentColor; stroke-width: 2.2; stroke-linecap: round; stroke-linejoin: round; }
  .music {
    flex: 0 0 auto; width: 2.6rem; height: 2.6rem; padding: 0; display: grid; place-items: center;
    border-radius: 50%; border: 1px solid #E6DCCF; background: rgba(255, 251, 244, .95); color: #4D6473; cursor: pointer;
    box-shadow: 0 4px 16px rgba(61, 42, 34, .22); transition: transform .2s, color .2s;
  }
  .music:hover { transform: scale(1.06); }
  .music:focus-visible { outline: 3px solid #1E5B8C; outline-offset: 2px; }
  .music.on { color: #1E5B8C; }
  svg { width: 1.3rem; height: 1.3rem; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
  .spk { fill: currentColor; }
  /* sound waves pulse gently while a song plays */
  .on .w1, .on .w2 { animation: pulse 1.6s ease-in-out infinite; }
  .on .w2 { animation-delay: .3s; }
  @keyframes pulse { 50% { opacity: .35; } }

  .now {
    margin: 0; display: flex; align-items: baseline; gap: .4rem; padding: .4rem .85rem; border-radius: 999px; white-space: nowrap;
    background: rgba(255, 251, 244, .97); border: 1px solid #E6DCCF; box-shadow: 0 4px 16px rgba(61, 42, 34, .18);
    font: 500 .82rem Quicksand, sans-serif; color: #4D6473; pointer-events: none;
  }
  .now b { font-weight: 800; color: #1E3F5C; }
  .now .note { color: #B5523B; font-weight: 800; }
  .now .by { color: #8C6A5C; }
  .now .by::before { content: '·'; margin-inline-end: .4rem; color: #C9B8A6; }

  @media (prefers-reduced-motion: reduce) { .on .w1, .on .w2 { animation: none; } }
  /* phones: above the Illustrations / Real notes switch, which sits bottom left there */
  @media (max-width: 640px) {
    .music-wrap { left: .5rem; bottom: 3.4rem; }
    .music { width: 2.2rem; height: 2.2rem; }
    svg { width: 1.1rem; height: 1.1rem; }
    .now { font-size: .72rem; padding: .3rem .65rem; }
    .hint span { font-size: 1.05rem; } .hint.ar span { font-size: .9rem; } .hint .arrow { width: 1.7rem; }
  }
</style>
