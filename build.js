const fs = require('fs');
const Packager = require('@turbowarp/packager');

(async () => {
  const data = fs.readFileSync('Tropical-Punch.sb3');
  const project = await Packager.loadProject(data, (type, a, b) => console.log(type, a, b));
  const packager = new Packager.Packager();
  packager.project = project;
  packager.options.app.packageName = 'Tropical Punch';
  packager.options.autoplay = false;
  const result = await packager.package();
  fs.mkdirSync('site', { recursive: true });
  fs.writeFileSync('site/index.html', result.data);
  console.log('Built site/index.html', result.data.length, 'bytes');
})().catch((e) => { console.error(e); process.exit(1); });
