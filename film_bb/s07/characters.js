// Characters in this video: name → spec (see bb-video explainer/references/characters.md)
// Swati: bun + bindi + teal kurta. Vinayak: receding grey hair + moustache + square glasses + mustard shirt.
window.CAST = {
  'स्वाती': {
    age: 'adult', face: 'oval', nose: 'small',
    hair: { style: 'bun', length: 'none', color: 'black' },
    earrings: true,
    outfit: { style: 'scoop', color: 'accent' },
    accent: '#1F8A84',
    parts: [{ layer: 'top', d: 'M-4,-46 A4,4 0 1,0 4,-46 A4,4 0 1,0 -4,-46 Z', fill: '#D6342C', stroke: '#D6342C', width: 1 }],   // bindi
  },
  'विनायक': {
    age: 'adult', face: 'square', nose: 'round',
    hair: { style: 'receding', length: 'short', color: 'gray' },
    facialHair: ['mustache'], facialHairColor: 'black',
    glasses: 'square',
    outfit: { style: 'collar', color: 'accent' },
    accent: '#C27C0E',
  },
};
