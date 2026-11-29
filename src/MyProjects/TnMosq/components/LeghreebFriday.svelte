<script>
	// Leghreeb as drawn on the About page, in his Friday look: cream jebba with gold embroidery and
	// a red chechia. Same drawing (buildCaptain); only the Friday pieces are shown.
	import meSvg from '../../../assets/PhotoMeThemed.svg?raw';
	import { buildCaptain } from '../../../components/leghreebArt.js';

	export let size = 64; // height in px
	const svg = buildCaptain(meSvg);
</script>

<span class="friday" style="height:{size}px; width:{Math.round((size * 657) / 1022)}px" aria-hidden="true">{@html svg}</span>

<style>
	.friday {
		display: block;
		line-height: 0;
		--face: #ffffff; --skin: #ffffff; --logo-bg: transparent; --logo-fill: #ffffff; --logo-ink: #2e3a40;
	}
	.friday :global(svg) { width: 100%; height: 100%; display: block; }
	/* only the Friday pieces (the rules About.svelte uses for data-outfit="jebba") */
	.friday :global(.o-jerseys), .friday :global(.o-umich), .friday :global(.o-dingri), .friday :global(.o-pajama),
	.friday :global(.o-kef), .friday :global(.f-tired), .friday :global(.f-asleep), .friday :global(.o-arms),
	.friday :global(.straw), .friday :global(.brain) { display: none; }
	.friday :global(.o-jebba), .friday :global(.chechia) { display: inline; }
</style>
