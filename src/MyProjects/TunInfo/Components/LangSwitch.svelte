<script>
  // Floating English / تونسي switch for the whole piece (the Arabic side is Tunisian Derja).
  import { lang } from '../i18n.js';
</script>

<div class="ls" role="radiogroup" aria-label="Language / اللغة" dir="ltr">
  <button type="button" role="radio" aria-checked={$lang === 'en'} class:on={$lang === 'en'} on:click={() => lang.set('en')} lang="en">English</button>
  <button type="button" role="radio" aria-checked={$lang === 'ar'} class:on={$lang === 'ar'} on:click={() => lang.set('ar')} lang="ar-TN">تونسي</button>
</div>

<style>
  .ls {
    position: fixed; right: 1rem; bottom: 1rem; z-index: 900; display: inline-flex; gap: .2rem; padding: .25rem;
    border-radius: 999px; background: rgba(255, 251, 244, .95); box-shadow: 0 4px 16px rgba(61, 42, 34, .22); border: 1px solid #E6DCCF;
  }
  button { font: 700 .88rem Quicksand, 'Tajawal', sans-serif; color: #4D6473; background: none; border: none; border-radius: 999px; padding: .4rem .9rem; cursor: pointer; }
  button[lang='ar-TN'] { font: 800 .98rem 'Tajawal', sans-serif; }
  button.on { background: #1E5B8C; color: #FFFFFF; }
  @media (max-width: 640px) { .ls { right: .5rem; bottom: .5rem; padding: .18rem; } button { padding: .26rem .55rem; font-size: .74rem; } button[lang='ar-TN'] { font-size: .84rem; } }
</style>
