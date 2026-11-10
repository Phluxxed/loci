module.exports = (output, context) => {
  let payload;
  try { payload = JSON.parse(output); }
  catch { return { pass: false, score: 0, reason: 'Malformed search JSON' }; }
  if (payload.type !== 'search' || payload.success !== true || !Array.isArray(payload.results)) {
    return { pass: false, score: 0, reason: 'Not a successful search response' };
  }
  const expected = context.vars.expected.files;
  if (!Array.isArray(expected) || expected.length === 0) throw new Error('Missing expected files');
  const found = new Set(payload.results.slice(0, 5).map(item => item.file_path));
  const missing = expected.filter(path => !found.has(path));
  return {
    pass: missing.length === 0,
    score: (expected.length - missing.length) / expected.length,
    reason: missing.length ? `Missing required files in top five: ${missing.join(', ')}` : 'All required files found in top five',
  };
};
