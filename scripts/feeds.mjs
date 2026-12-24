import {execFileSync} from 'node:child_process';
import {createPublicKey, verify} from 'node:crypto';
import {mkdirSync, readFileSync, writeFileSync} from 'node:fs';
import {releases, repo} from '../src/catalog.mjs';

const key = createPublicKey({type:'spki', format:'der', key:Buffer.concat([
  Buffer.from('302a300506032b6570032100','hex'),
  Buffer.from(readFileSync('scripts/update.pub','utf8'),'base64'),
])});
const desktop = {
  'windows-x86_64':'windows-amd64.zip', 'linux-x86_64':'linux-amd64.tar.gz',
  'macos-x86_64':'macos-amd64.tar.gz', 'macos-aarch64':'macos-arm64.tar.gz',
};
for (const [feed, targets] of Object.entries({desktop,android:{'android-aarch64':'android-arm64.apk'}})) {
  const required = ['latest.json','latest.json.sig',...Object.values(targets).map(t=>'yunn-client-'+t)];
  const release = releases.find(r => (feed === 'android' ? /^android-/ : /^(desktop|core)-/).test(r.tag_name)
    && required.every(name => r.assets.some(a => a.name === name && a.state === 'uploaded' && a.size > 0)));
  if (!release) continue;
  const base = `${repo}/download/${release.tag_name}/`;
  const get = name => execFileSync('curl',['-fsSL','--retry','3',base+name],{maxBuffer:65536});
  const bytes = get('latest.json'), sig = get('latest.json.sig');
  if (!verify(null,Buffer.concat([Buffer.from('nsh-updater-manifest\0'),bytes]),key,Buffer.from(sig.toString(),'base64')))
    throw Error('Invalid signature: '+feed);
  const data = JSON.parse(bytes);
  if (data.id !== 'tech.yunn.'+feed || data.version !== release.tag_name.split('-v')[1]) throw Error('Wrong release');
  // Older signed manifests have four desktop targets. Never invent missing assets.
  if (feed === 'desktop') {
    for (const [platform, suffix] of [['windows-aarch64','windows-arm64.zip'], ['linux-aarch64','linux-arm64.tar.gz']]) {
      if (platform in data.platforms || release.assets.some(a => a.name === 'yunn-client-'+suffix)) targets[platform] = suffix;
    }
  }
  for (const [platform,suffix] of Object.entries(targets)) {
    const asset = release.assets.find(a=>a.name==='yunn-client-'+suffix);
    const p = data.platforms[platform];
    if (p.url !== base+asset.name || p.size !== asset.size || !/^[a-f0-9]{64}$/.test(p.sha256)
        || (asset.digest && asset.digest !== 'sha256:'+p.sha256)) throw Error('Invalid asset: '+platform);
  }
  mkdirSync('dist/'+feed,{recursive:true});
  writeFileSync(`dist/${feed}/latest.json`,bytes);
  writeFileSync(`dist/${feed}/latest.json.sig`,sig);
}
