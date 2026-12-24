/* Drawn garments (used when a piece has no photo) and the painted doors. */
const Art = (() => {
  const L = 'fill="none" stroke="#1d1730" stroke-opacity=".38" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"';
  const shapes = {
    top: ['M38 24 L20 33 8 56 24 65 30 57 V104 Q60 110 90 104 V57 L96 65 112 56 100 33 82 24 Q60 42 38 24Z', 'M38 24Q60 42 82 24M30 57V46M90 57V46M44 26Q60 49 76 26'],
    bottom: ['M36 14H84L95 112 H69 L60 46 51 112H25Z', 'M35 23H85M60 23V46M39 24Q40 35 34 38M81 24Q80 35 86 38'],
    dress: ['M44 14 L40 34 Q46 46 43 54 L20 106 Q60 118 100 106 L77 54 Q74 46 80 34 L76 14 Q70 32 60 32 Q50 32 44 14Z', 'M43 54Q60 60 77 54M50 60L42 108M60 60V112M70 60L78 108'],
    outerwear: ['M44 14 L22 26 10 86 25 90 33 54 28 110 H92 L87 54 95 90 110 86 98 26 76 14 60 28Z', 'M44 14L38 34 52 40 60 28 68 40 82 34 76 14M60 28V110M54 56h.1M54 72h.1M54 88h.1M36 78H48M72 78H84'],
    shoes: ['M10 50 Q22 58 32 50 Q44 72 58 76 Q68 80 66 90 H12 Q6 70 10 50Z M58 38 Q70 46 80 38 Q90 58 104 63 Q116 67 113 79 H72 Q68 74 60 70 Q54 54 58 38Z', 'M12 84H66M70 74H113M34 58L42 52M41 65L48 58M82 46L90 41M89 53L96 47'],
    accessory: ['M22 50 H98 L106 104 Q60 112 14 104Z M38 50 Q38 16 60 16 Q82 16 82 50 H74 Q74 25 60 25 Q46 25 46 50Z', 'M20 63Q60 86 100 63M55 72h10v11h-10z']
  };
  let n = 0;
  function garment(type, colourId) {
    const c = Logic.colour(colourId), [body, lines] = shapes[type] || shapes.top, id = 'g' + (++n);
    const fill = c.pattern ? `url(#${id})` : c.hex;
    const defs = c.pattern ? `<defs><pattern id="${id}" width="18" height="18" patternUnits="userSpaceOnUse"><path fill="#a63d62" d="M0 0h18v18H0z"/><circle cx="4.5" cy="4.5" r="3" fill="#f2cf83"/><circle cx="13.5" cy="13.5" r="3" fill="#7fc0b2"/></pattern></defs>` : '';
    return `<svg viewBox="0 0 120 124" aria-hidden="true">${defs}<path d="${body}" fill="${fill}" stroke="#1d1730" stroke-opacity=".5" stroke-width="2.2" stroke-linejoin="round"/><path d="${lines}" ${L}/></svg>`;
  }

  /* One door: a flowering stem climbing to a moon. The other door is its mirror image. */
  function door() {
    const x = y => 150 + 34 * Math.sin((y - 180) / 62);
    let stem = 'M150 566', leaves = '', blooms = '';
    for (let y = 560; y >= 196; y -= 6) stem += ` L${x(y).toFixed(1)} ${y}`;
    for (let y = 536, i = 0; y > 214; y -= 27, i++) {
      const s = i % 2 ? 1 : -1, X = x(y);
      leaves += `<path transform="translate(${X.toFixed(1)} ${y}) scale(${s} 1) rotate(-24)" d="M0 0Q14-20 40-10Q26 10 0 0M4-1Q20-6 32-7"/>`;
      if (i % 3 === 1) {
        const bx = X - s * 46, by = y - 20;
        blooms += `<path fill="none" d="M${X.toFixed(1)} ${y}Q${(X - s * 22).toFixed(1)} ${y + 4} ${bx.toFixed(1)} ${by}"/><g transform="translate(${bx.toFixed(1)} ${by})">` +
          [0, 72, 144, 216, 288].map(r => `<ellipse class="petal" rx="7.5" ry="12" cy="-13" transform="rotate(${r})"/>`).join('') + '<circle class="eye" r="6"/></g>';
      }
    }
    const star = (a, b, r) => `<path class="star" d="M${a} ${b - r}Q${a} ${b} ${a + r} ${b}Q${a} ${b} ${a} ${b + r}Q${a} ${b} ${a - r} ${b}Q${a} ${b} ${a} ${b - r}"/>`;
    return `<svg class="paint" viewBox="0 0 300 640" preserveAspectRatio="xMidYMid meet" aria-hidden="true">
      <g class="frame"><path d="M26 614V150Q26 26 150 26T274 150V614Z"/><path d="M38 602V152Q38 38 150 38T262 152V602Z"/></g>
      <path class="moon" d="M164 78A48 48 0 1 0 186 150A39 39 0 1 1 164 78Z"/>
      ${star(196, 104, 15)}${star(92, 176, 9)}${star(214, 178, 8)}${star(98, 82, 6)}${star(222, 140, 5)}
      <g class="vine"><path fill="none" d="${stem}"/>${leaves}${blooms}</g></svg>`;
  }
  const hanger = '<svg class="hanger" viewBox="0 0 80 34" aria-hidden="true"><path d="M40 18V13Q47 11 46 6Q44 1 39 2Q35 3 35 7M40 18L6 32H74Z"/></svg>';
  return { garment, door, hanger };
})();
