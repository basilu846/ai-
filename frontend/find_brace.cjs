const fs = require('fs');
const content = fs.readFileSync('src/views/admin/AdminReviews.vue', 'utf8');

// Extract style section
const styleMatch = content.match(/<style[^>]*>([\s\S]*?)<\/style>/);
if (!styleMatch) {
  console.log('No style section found');
  process.exit(1);
}

const styleContent = styleMatch[1];
const lines = styleContent.split('\n');

let braceCount = 0;
let openBraces = [];
let closeBraces = [];

for (let i = 0; i < lines.length; i++) {
  const line = lines[i];
  let lineBraceCount = 0;
  for (const char of line) {
    if (char === '{') {
      braceCount++;
      lineBraceCount++;
      openBraces.push({ line: i + 1, col: line.indexOf('{'), text: line.trim() });
    } else if (char === '}') {
      braceCount--;
      lineBraceCount--;
      closeBraces.push({ line: i + 1, col: line.indexOf('}'), text: line.trim() });
    }
  }
  if (lineBraceCount !== 0) {
    console.log(`Line ${i + 1} has ${lineBraceCount > 0 ? 'extra opening' : 'extra closing'} brace(s):`, line.trim());
  }
}

console.log('\nTotal open braces:', openBraces.length);
console.log('Total close braces:', closeBraces.length);
console.log('Difference:', openBraces.length - closeBraces.length);

// Show all opening braces
console.log('\nOpening braces:');
openBraces.forEach(b => console.log(`  Line ${b.line}: ${b.text}`));

console.log('\nClosing braces:');
closeBraces.forEach(b => console.log(`  Line ${b.line}: ${b.text}`));
