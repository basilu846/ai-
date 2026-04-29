const fs = require('fs');
const content = fs.readFileSync('src/views/admin/AdminReviews.vue', 'utf8');
const open = (content.match(/\{/g) || []).length;
const close = (content.match(/\}/g) || []).length;
console.log('Open braces:', open);
console.log('Close braces:', close);
console.log('Difference:', open - close);
if (open !== close) {
  console.log('ERROR: Braces are NOT balanced!');
}
