<%*
const sel = tp.file.selection();
const macros = {
  glow: 'glow',
  mother: 'glow-mother',
  child: 'glow-children',
  magic: 'magic'
};

const input = await tp.system.prompt(
  "Macro? (glow / mother / child / magic)"
);

if (!macros[input]) {
  tR += sel;
} else {
  tR += `<span class="${macros[input]}">${sel}</span>`;
}
%>