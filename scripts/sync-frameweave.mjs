/** Only verified standard PrismCanvas binaries replace the release-page target. */
export function releaseDownloadUrl(projectId, release, version) {
  const fallback = release.html_url;
  if (projectId !== 'frameweave' || release.draft || release.prerelease ||
      !/^\d+\.\d+\.\d+$/.test(version) || ![version, `v${version}`].includes(release.tag_name)) return fallback;
  const name = `PrismCanvas-v${version}-Windows-x64.zip`;
  const candidates = (Array.isArray(release.assets) ? release.assets : []).filter(asset => asset?.name === name);
  if (candidates.length !== 1) return fallback;
  const asset = candidates[0];
  const expected = `https://github.com/NOXEVYR/frameweave/releases/download/${encodeURIComponent(release.tag_name)}/${name}`;
  return asset.state === 'uploaded' && Number.isSafeInteger(asset.size) && asset.size > 0 &&
    asset.browser_download_url === expected ? expected : fallback;
}
