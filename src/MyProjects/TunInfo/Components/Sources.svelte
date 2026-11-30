<script>
  // Sources and method, at the very end of the piece. Always in English, in both versions.
  import STRINGS from '../strings.js';
  const en = (k) => STRINGS[k]?.en ?? k;
  const GROUPS = [
    { h: 'srcData', items: ['srcData1', 'srcData2', 'srcData3'] },
    { h: 'srcImages', items: ['srcImg2', 'srcImg4', 'srcImg1', 'srcImg3', 'srcImg5'] },
    { h: 'srcMethod', items: ['srcM7', 'srcM1', 'srcM2', 'srcM4', 'srcM4b', 'srcM4c', 'srcM5', 'srcM8'] },
    { h: 'srcMusic', items: ['srcMusic1'] },
  ];
</script>

<div class="src" lang="en" dir="ltr">
  {#each GROUPS as g}
    <section class:full={g.h === 'srcMusic'}>
      <h4>{en(g.h)}</h4>
      <ul>{#each g.items as k}<li>{@html en(k)}</li>{/each}</ul>
    </section>
  {/each}
  <p class="upd">{en('srcUpdated')}</p>
</div>

<style>
  .src { display: grid; grid-template-columns: 1fr 1fr 1.4fr; gap: 1.4rem; font-family: Quicksand, Tajawal, sans-serif; color: #4D5A60; padding: 1.2rem 1.3rem; border-radius: 14px; background: rgba(30, 63, 92, .05); border: 1px solid rgba(30, 63, 92, .12); }
  h4 { margin: 0 0 .4rem; font-size: .75rem; font-weight: 800; letter-spacing: .12em; text-transform: uppercase; color: #1E3F5C; }
  ul { margin: 0; padding-inline-start: 1.1rem; display: grid; gap: .35rem; }
  li { font-size: .82rem; line-height: 1.5; }
  li :global(a) { color: #1E5B8C; font-weight: 700; }
  .upd { grid-column: 1 / -1; margin: 0; font-size: .78rem; font-weight: 700; color: #8A7A6B; }
  .full { grid-column: 1 / -1; }   /* music: one line across the bottom */
  @media (max-width: 820px) { .src { grid-template-columns: minmax(0, 1fr); } }
</style>
