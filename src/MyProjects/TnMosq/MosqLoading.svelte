<!-- Shown while the mosque piece's code downloads: a small mosque laid in mosaic tiles, centred on the
     page's navy, with a few tiles turning over at a time. Self-contained (no canvas, no imports) because
     it ships with the main bundle and has to appear instantly. -->
<script>
	// 17 × 19 tiles. . sky  W whitewash  w shade  G green cap  Y gold  K door/window  A sand
	const ART = [
		'..Y.Y............',
		'...Y.............',
		'...Y.............',
		'..GGG............',
		'..WWw.....Y.Y....',
		'..WKw......Y.....',
		'..WWw......Y.....',
		'..WWw....WWWw....',
		'..WWw...WWWWww...',
		'..WKw..WWWWWwww..',
		'..WWw..WWWWWwww..',
		'..WWw.wwwwwwwwww.',
		'..WWwWWWWWWWWWWw.',
		'..WKwWWKWWKWWKWw.',
		'..WWwWWKWWKWWKWw.',
		'..WWwWWWWWWWWWWw.',
		'..WWwWWWWKKWWWWw.',
		'..WWwWWWWKKWWWWw.',
		'AAAAAAAAAAAAAAAAA'
	];
	const COLOR = { '.': null, W: '#f6f3ec', w: '#d3d0c8', G: '#2f7a55', Y: '#e0ad48', K: '#2a1d16', A: '#d9bc8c' };
	const SKY = ['#14306a', '#173a7a', '#1d4790', '#22529e', '#112a5e'];

	// fixed pseudo-random per tile: sky shade and when the tile turns
	const h = (i, k) => {
		let x = Math.imul(i ^ 0x9e3779b9, 0x85ebca6b) ^ Math.imul(k + 1, 0xc2b2ae35);
		x ^= x >>> 13;
		return ((Math.imul(x, 0x27d4eb2f) ^ (x >>> 16)) >>> 0) / 4294967296;
	};
	const tiles = ART.flatMap((row, r) =>
		[...row.padEnd(17, '.')].map((t, c) => {
			const i = r * 17 + c;
			return { bg: COLOR[t] || SKY[Math.floor(h(i, 1) * SKY.length)], delay: (h(i, 2) * 6).toFixed(2) };
		})
	);
</script>

<div class="loading" role="status" aria-live="polite">
	<div class="art" aria-hidden="true">
		{#each tiles as t}<i style="background:{t.bg}; animation-delay:{t.delay}s" />{/each}
	</div>
	<p class="caption">Laying the tiles…</p>
	<span class="sr">Loading…</span>
</div>

<style>
	.loading {
		min-height: 100vh;
		background: #0a1630;
		display: flex;
		flex-direction: column;
		align-items: center;
		justify-content: center;
		gap: 18px;
	}
	.art {
		display: grid;
		grid-template-columns: repeat(17, 9px);
		grid-auto-rows: 9px;
		gap: 1px;
		padding: 1px;
		background: #0a1630;
		perspective: 300px;
	}
	.art i {
		display: block;
		box-shadow: inset 1px 1px 0 rgba(255, 255, 255, 0.12), inset -1px -1px 0 rgba(0, 0, 0, 0.18);
		animation: turn 6s ease-in-out infinite;
	}
	/* each tile turns over once in its 6-second cycle, at its own moment */
	@keyframes turn {
		0%, 8% { transform: rotateY(0deg); filter: brightness(1); }
		4% { transform: rotateY(90deg); filter: brightness(0.6); }
	}
	.caption {
		margin: 0;
		font-family: 'Work Sans', system-ui, sans-serif;
		font-size: 0.85rem;
		letter-spacing: 0.18em;
		text-transform: uppercase;
		color: #cdb88f;
	}
	.sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); }
	@media (prefers-reduced-motion: reduce) { .art i { animation: none; } }
</style>
