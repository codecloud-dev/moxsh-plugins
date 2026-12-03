// 校验 catalog entry.path 是仓库内的安全相对路径：防路径穿越与绝对路径。
// 只做字符串判定，不碰文件系统，便于独立单测。
export function isSafeEntryPath(p) {
  if (typeof p !== 'string' || p.length === 0) return false;
  if (p.startsWith('/') || p.includes('\\')) return false;      // 绝对路径 / Windows 分隔符
  const segs = p.split('/');
  if (segs.some((s) => s === '..' || s === '' || s === '.')) return false;
  return /^[A-Za-z0-9._-]+(?:\/[A-Za-z0-9._-]+)*$/.test(p);
}
