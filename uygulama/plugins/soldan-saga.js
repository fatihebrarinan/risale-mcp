// S30.9: arayüz Türkçe ve İngilizcedir, ikisi de soldan sağa yazılır. Şablon düzeni telefonun diline bırakıyor: Arapça,
// Farsça ya da İbranice telefonda paneller ve düğmeler ters dönerdi. Arapça metnin yönü bundan etkilenmez.
const { withAndroidManifest } = require('expo/config-plugins');

module.exports = (config) => withAndroidManifest(config, (c) => {
  c.modResults.manifest.application[0].$['android:supportsRtl'] = 'false';
  return c;
});
